"""Parser for Yarn yarn.lock files.

Handles the Yarn Classic (v1) lockfile format.
Yarn lockfiles use a custom text format with indentation-based blocks.
"""

import re
from typing import Dict, List, Optional

from locklens.parsers import BaseParser, Dependency, ParseResult


class YarnParser(BaseParser):
    """Parser for Yarn yarn.lock files.

    Supports Yarn Classic (v1) lockfile format.
    Yarn v2+ (Berry) uses a different format but this parser handles the common cases.
    """

    file_type = "yarn"
    file_patterns = ["yarn.lock"]

    def parse(self, file_path: str) -> ParseResult:
        """Parse a Yarn yarn.lock file.

        Args:
            file_path: Path to the yarn.lock file.

        Returns:
            ParseResult with extracted dependencies.
        """
        content = self._read_file(file_path)
        result = ParseResult(
            lock_file_type=self.file_type,
            lock_file_path=file_path,
        )

        # Extract metadata
        yarn_version_match = re.search(r"# yarn lockfile v(\d+)", content)
        if yarn_version_match:
            result.metadata["yarnVersion"] = yarn_version_match.group(1)

        # Parse entries
        entries = self._parse_entries(content)
        direct_deps = self._extract_direct_deps(entries)

        for entry in entries:
            dep = self._entry_to_dependency(entry, direct_deps)
            if dep:
                result.dependencies.append(dep)

        return result

    def _parse_entries(self, content: str) -> List[Dict]:
        """Parse yarn.lock entries.

        Each entry starts with a package spec line (possibly multiple lines for
        different version specifiers) followed by an indented block of metadata.

        Args:
            content: Raw yarn.lock file content.

        Returns:
            List of entry dicts with 'specs', 'version', 'resolved', 'dependencies', 'optional' keys.
        """
        entries: List[Dict] = []
        lines = content.split("\n")
        i = 0

        while i < len(lines):
            line = lines[i].strip()

            # Skip comments and empty lines
            if not line or line.startswith("#"):
                i += 1
                continue

            # Check if this is a package spec line
            # Package specs start with a quote or are unquoted like "debug@^4.3.4:"
            if line.startswith('"') or self._is_package_spec(line):
                specs: List[str] = []
                # Collect all spec lines (they can span multiple lines)
                while i < len(lines) and (
                    lines[i].strip().startswith('"')
                    or lines[i].strip().startswith(",")
                    or self._is_package_spec(lines[i].strip())
                ):
                    spec_line = lines[i].strip().rstrip(",")
                    if spec_line and spec_line != ",":
                        specs.append(spec_line)
                    i += 1

                # Now parse the metadata block
                meta: Dict = {
                    "specs": specs,
                    "version": "",
                    "resolved": "",
                    "dependencies": {},
                    "optionalDependencies": {},
                }

                while i < len(lines) and lines[i].startswith("  "):
                    meta_line = lines[i].strip()
                    if meta_line.startswith("version"):
                        meta["version"] = self._extract_quoted(meta_line)
                    elif meta_line.startswith("resolved"):
                        meta["resolved"] = self._extract_quoted(meta_line)
                    elif meta_line.startswith("dependencies"):
                        meta["dependencies"] = self._parse_dep_block(lines, i)
                    elif meta_line.startswith("optionalDependencies"):
                        meta["optionalDependencies"] = self._parse_dep_block(lines, i)
                    elif meta_line.startswith("peerDependencies"):
                        pass  # Skip peer dependencies
                    i += 1

                if meta["version"]:
                    entries.append(meta)
                continue
            else:
                i += 1
                continue

        return entries

    @staticmethod
    def _is_package_spec(line: str) -> bool:
        """Check if a line is a package specification line.

        Package specs match patterns like:
        - "package@version":
        - @scope/package@version:

        Args:
            line: Stripped line from yarn.lock.

        Returns:
            True if this looks like a package spec.
        """
        if not line:
            return False
        # Lines like "debug@^4.3.4:" or "express@^4.18.2:"
        if re.match(r'^[a-zA-Z0-9@._-]+@', line) and line.endswith(":"):
            return True
        # Lines like "@types/node@^18.0.0":
        if line.startswith("@") and "@" in line[1:] and line.endswith(":"):
            return True
        return False

    def _extract_quoted(self, line: str) -> str:
        """Extract a quoted string value from a line.

        Args:
            line: A line like 'version "1.2.3"'

        Returns:
            The unquoted value string.
        """
        match = re.search(r'"([^"]*)"', line)
        if match:
            return match.group(1)
        return ""

    def _parse_dep_block(self, lines: List[str], start_idx: int) -> Dict[str, str]:
        """Parse a dependency block (indented key-value pairs).

        Args:
            lines: All lines of the file.
            start_idx: Index of the block start line.

        Returns:
            Dict mapping dependency names to version specifiers.
        """
        deps: Dict[str, str] = {}
        i = start_idx + 1
        while i < len(lines) and lines[i].startswith("    "):
            line = lines[i].strip()
            match = re.match(r'^"?([^"]+)"?\s+"([^"]*)"', line)
            if match:
                deps[match.group(1)] = match.group(2)
            i += 1
        return deps

    def _extract_direct_deps(self, entries: List[Dict]) -> List[str]:
        """Extract direct dependency names from entries.

        Direct dependencies are those that appear as top-level specs
        (without a version prefix like 'npm:...').

        Args:
            entries: List of parsed entries.

        Returns:
            List of direct dependency names.
        """
        direct: List[str] = []
        for entry in entries:
            for spec in entry.get("specs", []):
                # Direct deps don't have version prefixes
                if "@" not in spec or spec.startswith("@"):
                    # Extract name from spec like "@scope/name" or "name"
                    match = re.match(r'^"?(@?[^@"\s]+)"?', spec)
                    if match:
                        name = match.group(1)
                        if name not in direct:
                            direct.append(name)
        return direct

    def _entry_to_dependency(
        self, entry: Dict, direct_deps: List[str]
    ) -> Optional[Dependency]:
        """Convert a parsed entry to a Dependency object.

        Args:
            entry: Parsed entry dict.
            direct_deps: List of direct dependency names.

        Returns:
            Dependency object or None if entry is invalid.
        """
        # Get the canonical name from specs
        name = ""
        for spec in entry.get("specs", []):
            # Use the first spec without version prefix
            match = re.match(r'^"?(@?[^@"\s]+)"?', spec)
            if match:
                name = match.group(1)
                break

        if not name:
            return None

        version = entry.get("version", "")
        resolved = entry.get("resolved", "")

        # Determine if dev dependency
        is_dev = bool(entry.get("optionalDependencies"))

        dep = Dependency(
            name=name,
            version=version,
            source="yarn",
            resolved_url=resolved,
            is_direct=name in direct_deps,
            is_dev=is_dev,
        )

        # Merge dependencies
        all_deps = entry.get("dependencies", {})
        dep.dependencies = list(all_deps.keys())

        return dep
