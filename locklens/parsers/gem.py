"""Parser for Ruby Gemfile.lock files.

Handles the Bundler Gemfile.lock format.
Gemfile.lock uses a YAML-like format with specific sections for
dependencies, platforms, and sources.
"""

import re
from typing import Dict, List, Optional, Set, Tuple

from locklens.parsers import BaseParser, Dependency, ParseResult


class GemParser(BaseParser):
    """Parser for Ruby Bundler Gemfile.lock files.

    Handles the standard Gemfile.lock format with sections:
    GIT, PATH, DEPENDENCIES, GEM, PLATFORMS, BUNDLED WITH.
    """

    file_type = "gem"
    file_patterns = ["Gemfile.lock"]

    def parse(self, file_path: str) -> ParseResult:
        """Parse a Gemfile.lock file.

        Args:
            file_path: Path to the Gemfile.lock file.

        Returns:
            ParseResult with extracted dependencies.
        """
        content = self._read_file(file_path)
        result = ParseResult(
            lock_file_type=self.file_type,
            lock_file_path=file_path,
        )

        # Extract metadata
        ruby_match = re.search(r'RUBY\s+VERSION\s+(.+)', content)
        if ruby_match:
            result.metadata["ruby_version"] = ruby_match.group(1).strip()

        bundler_match = re.search(r'BUNDLED WITH\s+(.+)', content)
        if bundler_match:
            result.metadata["bundler_version"] = bundler_match.group(1).strip()

        # Parse sections
        sections = self._parse_sections(content)

        # Get direct dependencies from DEPENDENCIES section
        direct_deps: Set[str] = set()
        dep_section = sections.get("DEPENDENCIES", [])
        for line in dep_section:
            match = re.match(r'^\s*([a-zA-Z0-9_-]+)', line)
            if match:
                direct_deps.add(match.group(1))

        # Parse GEM section for actual resolved dependencies
        gem_section = sections.get("GEM", [])
        specs = self._parse_gem_specs(gem_section)

        for spec in specs:
            dep = self._spec_to_dependency(spec, direct_deps)
            if dep:
                result.dependencies.append(dep)

        # Parse GIT and PATH sections
        for section_name in ("GIT", "PATH"):
            section = sections.get(section_name, [])
            git_specs = self._parse_git_path_specs(section, section_name.lower())
            for spec in git_specs:
                dep = self._spec_to_dependency(spec, direct_deps)
                if dep:
                    result.dependencies.append(dep)

        return result

    def _parse_sections(self, content: str) -> Dict[str, List[str]]:
        """Parse Gemfile.lock into sections.

        Each section starts with an all-caps header and continues until
        the next section header or end of file.

        Args:
            content: Raw file content.

        Returns:
            Dict mapping section names to lists of content lines.
        """
        sections: Dict[str, List[str]] = {}
        current_section: Optional[str] = None
        current_lines: List[str] = []

        for line in content.split("\n"):
            stripped = line.strip()

            # Check for section headers (all caps, possibly with spaces)
            if re.match(r'^[A-Z][A-Z\s]+$', stripped) and len(stripped) > 1:
                if current_section:
                    sections[current_section] = current_lines
                current_section = stripped.strip()
                current_lines = []
            elif current_section:
                current_lines.append(line)

        if current_section:
            sections[current_section] = current_lines

        return sections

    def _parse_gem_specs(self, lines: List[str]) -> List[Dict]:
        """Parse gem specifications from the GEM section.

        Gems are listed as indented entries with name, version, and optionally
        a list of dependencies.

        Args:
            lines: Lines from the GEM section.

        Returns:
            List of gem spec dicts.
        """
        specs: List[Dict] = []
        i = 0
        in_specs = False

        while i < len(lines):
            stripped = lines[i].strip()

            if stripped == "specs:":
                in_specs = True
                i += 1
                continue

            if in_specs:
                indent = len(lines[i]) - len(lines[i].lstrip())

                # Spec entry (indent level 4)
                if indent == 4 and stripped:
                    spec: Dict = {"dependencies": []}
                    # Parse the spec line
                    # Format: name (version) or name (version) [platforms]
                    match = re.match(r'^([a-zA-Z0-9_-]+)\s+\(([^)]+)\)', stripped)
                    if match:
                        spec["name"] = match.group(1)
                        spec["version"] = match.group(2)

                        # Check for platforms
                        plat_match = re.search(r'\[([^\]]+)\]$', stripped)
                        if plat_match:
                            spec["platforms"] = plat_match.group(1)

                        # Parse dependencies (indented under the spec)
                        i += 1
                        while i < len(lines):
                            dep_indent = len(lines[i]) - len(lines[i].lstrip())
                            if dep_indent <= 4:
                                break
                            dep_line = lines[i].strip()
                            dep_match = re.match(
                                r'^([a-zA-Z0-9_-]+)\s+\(([^)]+)\)',
                                dep_line,
                            )
                            if dep_match:
                                spec["dependencies"].append(dep_match.group(1))
                            i += 1

                        specs.append(spec)
                        continue
                elif indent < 4:
                    in_specs = False

            i += 1

        return specs

    def _parse_git_path_specs(self, lines: List[str], source_type: str) -> List[Dict]:
        """Parse gem specifications from GIT or PATH sections.

        Args:
            lines: Lines from the GIT or PATH section.
            source_type: 'git' or 'path'.

        Returns:
            List of gem spec dicts.
        """
        specs: List[Dict] = []
        current_remote = ""
        current_specs: List[Dict] = []

        for line in lines:
            stripped = line.strip()
            indent = len(line) - len(line.lstrip())

            if indent == 0 and stripped:
                # Remote or path line
                if stripped.startswith("remote:") or stripped.startswith("path:"):
                    if current_specs:
                        specs.extend(current_specs)
                        current_specs = []
                    current_remote = stripped.split(":", 1)[1].strip()
            elif indent == 2 and stripped:
                # Gem spec line
                match = re.match(r'^([a-zA-Z0-9_-]+)\s+\(([^)]+)\)', stripped)
                if match:
                    specs.append({
                        "name": match.group(1),
                        "version": match.group(2),
                        "source": current_remote,
                        "dependencies": [],
                    })

        if current_specs:
            specs.extend(current_specs)

        return specs

    def _spec_to_dependency(
        self, spec: Dict, direct_deps: Set[str]
    ) -> Optional[Dependency]:
        """Convert a gem spec to a Dependency object.

        Args:
            spec: Gem spec dict.
            direct_deps: Set of direct dependency names.

        Returns:
            Dependency object or None.
        """
        name = spec.get("name", "")
        version = spec.get("version", "")
        source = spec.get("source", "rubygems")

        if not name:
            return None

        return Dependency(
            name=name,
            version=version,
            source=source,
            is_direct=name in direct_deps,
            is_dev=False,
            dependencies=spec.get("dependencies", []),
        )
