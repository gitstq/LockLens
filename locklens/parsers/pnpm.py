"""Parser for pnpm-lock.yaml files.

Handles the pnpm lockfile format (v5+ and v6+).
pnpm lockfiles use YAML format with a specific structure.
"""

import re
from typing import Dict, List, Optional, Tuple

from locklens.parsers import BaseParser, Dependency, ParseResult


class PnpmParser(BaseParser):
    """Parser for pnpm-lock.yaml files.

    Supports pnpm lockfile format v5 and v6+.
    Uses a simple YAML-like parser (no PyYAML dependency).
    """

    file_type = "pnpm"
    file_patterns = ["pnpm-lock.yaml"]

    def parse(self, file_path: str) -> ParseResult:
        """Parse a pnpm-lock.yaml file.

        Args:
            file_path: Path to the pnpm-lock.yaml file.

        Returns:
            ParseResult with extracted dependencies.
        """
        content = self._read_file(file_path)
        result = ParseResult(
            lock_file_type=self.file_type,
            lock_file_path=file_path,
        )

        # Extract metadata
        version_match = re.search(r"lockfileVersion:\s*['\"]?([\d.]+)", content)
        if version_match:
            result.metadata["lockfileVersion"] = version_match.group(1)

        # Parse the YAML content
        data = self._parse_yaml(content)
        if not data:
            result.errors.append("Failed to parse YAML content")
            return result

        # Get direct dependencies
        direct_deps: List[str] = []
        importers = data.get("importers", {})
        if importers:
            for importer_name, importer_data in importers.items():
                if isinstance(importer_data, dict):
                    direct_deps.extend(
                        list(importer_data.get("dependencies", {}).keys())
                    )
                    direct_deps.extend(
                        list(importer_data.get("devDependencies", {}).keys())
                    )

        # Parse packages
        packages = data.get("packages", {})
        if not packages and "packages:" in content:
            # Fallback: try to parse packages section from raw content
            packages = self._parse_packages_section(content)

        for pkg_key, pkg_info in packages.items():
            if not isinstance(pkg_info, dict):
                continue

            dep = self._parse_package_entry(pkg_key, pkg_info, direct_deps)
            if dep:
                result.dependencies.append(dep)

        return result

    def _parse_yaml(self, content: str) -> Dict:
        """Simple YAML parser for pnpm lockfile structure.

        Handles basic YAML structures: key-value pairs, nested dicts, lists.
        Does NOT handle complex YAML features like anchors, aliases, or multiline strings.

        Args:
            content: Raw YAML content.

        Returns:
            Parsed dictionary structure.
        """
        result: Dict = {}
        stack: List[Tuple[Dict, int]] = [(result, 0)]
        current_list: Optional[List] = None
        list_parent_key: Optional[str] = None

        for line in content.split("\n"):
            # Skip empty lines and comments
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue

            # Calculate indentation level
            indent = len(line) - len(line.lstrip())

            # Pop stack to find the right parent
            while stack and stack[-1][1] >= indent:
                stack.pop()

            if not stack:
                continue

            current_dict, _ = stack[-1]

            # Handle list items
            if stripped.startswith("- "):
                item_value = stripped[2:].strip()
                if current_list is not None:
                    # Try to parse as key-value
                    kv_match = re.match(r'^"?([^":]+)"?\s*:\s*(.+)$', item_value)
                    if kv_match:
                        item_dict = {kv_match.group(1).strip(): self._parse_value(kv_match.group(2).strip())}
                        current_list.append(item_dict)
                    else:
                        current_list.append(self._parse_value(item_value))
                continue

            # Handle key-value pairs
            kv_match = re.match(r'^["\']?([^"\':]+)["\']?\s*:\s*(.*)$', stripped)
            if kv_match:
                key = kv_match.group(1).strip()
                value_str = kv_match.group(2).strip()

                if value_str:
                    current_dict[key] = self._parse_value(value_str)
                else:
                    current_dict[key] = {}
                    stack.append((current_dict[key], indent))
            elif stripped.endswith(":"):
                key = stripped[:-1].strip().strip('"').strip("'")
                current_dict[key] = {}
                stack.append((current_dict[key], indent))

        return result

    def _parse_value(self, value: str) -> object:
        """Parse a YAML value string.

        Args:
            value: The value string.

        Returns:
            Parsed value (str, int, float, bool, or None).
        """
        # Remove quotes
        if (value.startswith('"') and value.endswith('"')) or \
           (value.startswith("'") and value.endswith("'")):
            return value[1:-1]

        # Boolean
        if value.lower() == "true":
            return True
        if value.lower() == "false":
            return False

        # None
        if value.lower() in ("null", "~", ""):
            return None

        # Number
        try:
            return int(value)
        except ValueError:
            pass
        try:
            return float(value)
        except ValueError:
            pass

        return value

    def _parse_packages_section(self, content: str) -> Dict:
        """Parse the packages section from raw YAML content.

        Fallback parser for the packages section when the main YAML parser
        doesn't capture it correctly.

        Args:
            content: Raw YAML content.

        Returns:
            Dict of package entries.
        """
        packages: Dict = {}
        in_packages = False
        current_pkg = ""
        current_info: Dict = {}

        for line in content.split("\n"):
            stripped = line.strip()

            if stripped.startswith("packages:"):
                in_packages = True
                continue

            if in_packages:
                indent = len(line) - len(line.lstrip())

                # New top-level section
                if indent == 0 and stripped and not stripped.startswith("#"):
                    if current_pkg:
                        packages[current_pkg] = current_info
                        current_pkg = ""
                        current_info = {}
                    if stripped.endswith(":"):
                        in_packages = False
                    continue

                # Package key (indent level 2)
                if indent == 2 and stripped:
                    if current_pkg:
                        packages[current_pkg] = current_info
                    current_pkg = stripped.rstrip(":")
                    current_info = {}
                    continue

                # Package info (indent level 4+)
                if indent >= 4 and current_pkg:
                    kv_match = re.match(r'^(\w+)\s*:\s*(.*)$', stripped)
                    if kv_match:
                        key = kv_match.group(1)
                        value = kv_match.group(2).strip().strip('"').strip("'")
                        current_info[key] = value

        if current_pkg:
            packages[current_pkg] = current_info

        return packages

    def _parse_package_entry(
        self, pkg_key: str, pkg_info: Dict, direct_deps: List[str]
    ) -> Optional[Dependency]:
        """Convert a package entry to a Dependency object.

        Args:
            pkg_key: The package key (e.g., '/lodash@4.17.21').
            pkg_info: Package metadata dict.
            direct_deps: List of direct dependency names.

        Returns:
            Dependency object or None.
        """
        # Parse name and version from key
        # Key format: /name@version or /@scope/name@version
        match = re.match(r'^/?(@?[^@/]+/[^@]+|[^@]+)@(.+)$', pkg_key)
        if not match:
            return None

        name = match.group(1)
        version = match.group(2)

        # Clean up version (remove peer/optional markers)
        version = re.sub(r'\s*\(.*\)', '', version)

        resolved = pkg_info.get("resolved", "")
        dev = pkg_info.get("dev", False)

        dep = Dependency(
            name=name,
            version=version,
            source="pnpm",
            resolved_url=resolved,
            is_direct=name in direct_deps,
            is_dev=bool(dev),
        )

        # Parse dependencies
        deps = pkg_info.get("dependencies", {})
        if isinstance(deps, dict):
            dep.dependencies = list(deps.keys())
        elif isinstance(deps, str):
            # Dependencies might be stored as a string in some formats
            dep.dependencies = []

        return dep
