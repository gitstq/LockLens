"""Parser for Poetry poetry.lock files.

Handles the poetry.lock TOML-like format.
Poetry lockfiles use a custom format that is similar to TOML but with
some differences. This parser handles the structure without requiring
the tomli/toml library.
"""

import re
from typing import Dict, List, Optional, Tuple

from locklens.parsers import BaseParser, Dependency, ParseResult


class PoetryParser(BaseParser):
    """Parser for Poetry poetry.lock files.

    Handles the poetry.lock format which uses a custom section-based structure.
    """

    file_type = "poetry"
    file_patterns = ["poetry.lock"]

    def parse(self, file_path: str) -> ParseResult:
        """Parse a Poetry poetry.lock file.

        Args:
            file_path: Path to the poetry.lock file.

        Returns:
            ParseResult with extracted dependencies.
        """
        content = self._read_file(file_path)
        result = ParseResult(
            lock_file_type=self.file_type,
            lock_file_path=file_path,
        )

        # Extract metadata
        version_match = re.search(r'lock-version\s*=\s*"([\d.]+)"', content)
        if version_match:
            result.metadata["lock_version"] = version_match.group(1)

        # Parse package entries
        packages = self._parse_packages(content)
        direct_deps = self._extract_direct_deps(content)

        for pkg in packages:
            dep = self._package_to_dependency(pkg, direct_deps)
            if dep:
                result.dependencies.append(dep)

        return result

    def _parse_packages(self, content: str) -> List[Dict]:
        """Parse all [[package]] sections from poetry.lock.

        Args:
            content: Raw file content.

        Returns:
            List of package dicts.
        """
        packages: List[Dict] = []
        lines = content.split("\n")
        i = 0

        while i < len(lines):
            line = lines[i].strip()

            if line == "[[package]]":
                pkg: Dict = {}
                i += 1
                while i < len(lines):
                    pkg_line = lines[i].strip()
                    # Stop at next section
                    if pkg_line.startswith("[[") or pkg_line.startswith("[") and not pkg_line.startswith("[["):
                        break
                    # Parse key-value
                    kv_match = re.match(r'^(\w+)\s*=\s*"(.*)"$', pkg_line)
                    if kv_match:
                        pkg[kv_match.group(1)] = kv_match.group(2)
                    i += 1
                if pkg.get("name"):
                    packages.append(pkg)
            else:
                i += 1

        return packages

    def _extract_direct_deps(self, content: str) -> List[str]:
        """Extract direct dependency names from [metadata.files] or extras sections.

        Poetry.lock doesn't explicitly mark direct vs transitive deps,
        but we can infer from the extras section.

        Args:
            content: Raw file content.

        Returns:
            List of direct dependency names.
        """
        direct: List[str] = []

        # Look for [metadata.extras] or content-hash
        # In poetry.lock, all packages listed are resolved dependencies
        # Direct deps are typically listed in pyproject.toml, not here
        # We'll mark all as potential direct deps since we can't distinguish

        # Try to parse [extras] section if present
        extras_match = re.search(
            r'\[extras\]\s*\n((?:\s+\S+\s*=\s*\[.*?\]\s*\n)*)',
            content,
        )
        if extras_match:
            extras_section = extras_match.group(1)
            for line in extras_section.split("\n"):
                match = re.match(r'\s*(\S+)\s*=', line)
                if match:
                    name = match.group(1).strip('"')
                    if name not in direct:
                        direct.append(name)

        return direct

    def _package_to_dependency(
        self, pkg: Dict, direct_deps: List[str]
    ) -> Optional[Dependency]:
        """Convert a package dict to a Dependency object.

        Args:
            pkg: Package dict from poetry.lock.
            direct_deps: List of direct dependency names.

        Returns:
            Dependency object or None.
        """
        name = pkg.get("name", "")
        version = pkg.get("version", "")
        source = pkg.get("source", "")

        # Parse optional field
        optional = pkg.get("optional", "false").lower() == "true"
        # Parse category (main, dev, test)
        category = pkg.get("category", "main")

        dep = Dependency(
            name=name,
            version=version,
            source=source if source else "pypi",
            is_direct=name in direct_deps,
            is_dev=category == "dev" or optional,
        )

        # Parse dependencies (stored as a list of strings like ["dep1", "dep2"])
        deps_str = pkg.get("dependencies", "")
        if deps_str:
            # Dependencies are stored as a Python-like list string
            deps = re.findall(r'"([^"]+)"', deps_str)
            dep.dependencies = deps

        # Parse optional dependencies
        optional_deps_str = pkg.get("optional-dependencies", "")
        if optional_deps_str:
            optional_deps = re.findall(r'"([^"]+)"', optional_deps_str)
            dep.dependencies.extend(optional_deps)

        return dep
