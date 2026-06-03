"""Parser for Rust Cargo.lock files.

Handles the Cargo.lock TOML format used by Rust's Cargo build system.
Cargo.lock uses TOML format with [[package]] entries.
"""

import re
from typing import Dict, List, Optional, Tuple

from locklens.parsers import BaseParser, Dependency, ParseResult


class CargoParser(BaseParser):
    """Parser for Rust Cargo.lock files.

    Handles the Cargo.lock TOML format with [[package]] entries.
    """

    file_type = "cargo"
    file_patterns = ["Cargo.lock"]

    def parse(self, file_path: str) -> ParseResult:
        """Parse a Cargo.lock file.

        Args:
            file_path: Path to the Cargo.lock file.

        Returns:
            ParseResult with extracted dependencies.
        """
        content = self._read_file(file_path)
        result = ParseResult(
            lock_file_type=self.file_type,
            lock_file_path=file_path,
        )

        # Extract metadata
        version_match = re.search(r'version\s*=\s*(\d+)', content)
        if version_match:
            result.metadata["lockfile_version"] = version_match.group(1)

        # Parse [[package]] entries
        packages = self._parse_packages(content)
        direct_deps = self._extract_direct_deps(content, packages)

        for pkg in packages:
            dep = self._package_to_dependency(pkg, direct_deps)
            if dep:
                result.dependencies.append(dep)

        return result

    def _parse_packages(self, content: str) -> List[Dict]:
        """Parse all [[package]] sections from Cargo.lock.

        Args:
            content: Raw file content.

        Returns:
            List of package dicts with keys: name, version, source, dependencies.
        """
        packages: List[Dict] = []
        lines = content.split("\n")
        i = 0

        while i < len(lines):
            line = lines[i].strip()

            if line == "[[package]]":
                pkg: Dict = {
                    "name": "",
                    "version": "",
                    "source": "",
                    "dependencies": [],
                }
                i += 1
                while i < len(lines):
                    pkg_line = lines[i].strip()
                    # Stop at next section
                    if pkg_line.startswith("[[") or (pkg_line.startswith("[") and not pkg_line.startswith("[[")):
                        break

                    # Parse key-value pairs (single line)
                    kv_match = re.match(r'^(\w+)\s*=\s*"(.*)"$', pkg_line)
                    if kv_match:
                        key = kv_match.group(1)
                        value = kv_match.group(2)
                        pkg[key] = value
                    elif pkg_line.startswith("dependencies"):
                        # Handle multi-line dependencies array
                        deps_value = self._parse_array_value(lines, i)
                        pkg["dependencies"] = deps_value
                        # Skip past the array
                        while i < len(lines) and "]" not in lines[i]:
                            i += 1

                    i += 1

                # Parse dependencies string into list if needed
                if pkg["dependencies"] and isinstance(pkg["dependencies"], str):
                    pkg["dependencies"] = self._parse_dependencies(pkg["dependencies"])

                if pkg["name"]:
                    packages.append(pkg)
            else:
                i += 1

        return packages

    def _parse_array_value(self, lines: List[str], start_idx: int) -> str:
        """Parse a TOML array value that may span multiple lines.

        Args:
            lines: All lines of the file.
            start_idx: Index of the line starting the array.

        Returns:
            Concatenated string of array contents.
        """
        parts: List[str] = []
        i = start_idx
        while i < len(lines):
            line = lines[i].strip()
            if line.startswith("dependencies"):
                # Extract any inline content
                eq_match = re.match(r'^dependencies\s*=\s*(.*)$', line)
                if eq_match:
                    rest = eq_match.group(1).strip()
                    if rest and rest != "[":
                        parts.append(rest)
            elif line.startswith('"'):
                parts.append(line)
            elif line == "]":
                break
            i += 1
        return " ".join(parts)

    def _parse_dependencies(self, deps_str: str) -> List[str]:
        """Parse a dependencies string into a list of dependency names.

        Dependencies can be specified as:
        - Simple: "dep-name"
        - With version: "dep-name 1.0"
        - With source: "dep-name 1.0 (registry+https://...)"
        - With features: "dep-name?/feature"

        Args:
            deps_str: Raw dependencies string from TOML.

        Returns:
            List of dependency names.
        """
        deps: List[str] = []
        # Split by comma, handling potential whitespace
        for dep in deps_str.split(","):
            dep = dep.strip().strip('"')
            if not dep:
                continue
            # Extract name (everything before version or source info)
            name_match = re.match(r'^([a-zA-Z0-9_-]+)', dep)
            if name_match:
                name = name_match.group(1)
                if name not in deps:
                    deps.append(name)
        return deps

    def _extract_direct_deps(
        self, content: str, packages: List[Dict]
    ) -> List[str]:
        """Extract direct dependency names from workspace members.

        In Cargo.lock, direct dependencies are not explicitly marked.
        We look at the workspace root package dependencies.

        Args:
            content: Raw file content.
            packages: List of parsed packages.

        Returns:
            List of direct dependency names.
        """
        direct: List[str] = []

        # Try to find workspace root dependencies
        # This is a heuristic: packages that depend on many others are likely
        # direct dependencies of the workspace
        pkg_names = {p["name"] for p in packages}

        # Build a dependency graph
        dep_graph: Dict[str, List[str]] = {}
        for pkg in packages:
            dep_graph[pkg["name"]] = pkg.get("dependencies", [])

        # Find root packages (packages not depended upon by others, or
        # the workspace member)
        workspace_match = re.search(r'\[workspace\]', content)
        if workspace_match:
            # Try to find workspace members
            members_match = re.search(r'members\s*=\s*\[([^\]]+)\]', content)
            if members_match:
                members_str = members_match.group(1)
                members = re.findall(r'"([^"]+)"', members_str)
                # Get the last component of each member path
                for member in members:
                    name = member.split("/")[-1]
                    if name in pkg_names:
                        direct.extend(dep_graph.get(name, []))

        if not direct:
            # Fallback: mark packages with no dependents as direct
            depended_on: set = set()
            for deps in dep_graph.values():
                depended_on.update(deps)
            for name in pkg_names:
                if name not in depended_on:
                    direct.append(name)

        return direct

    def _package_to_dependency(
        self, pkg: Dict, direct_deps: List[str]
    ) -> Optional[Dependency]:
        """Convert a package dict to a Dependency object.

        Args:
            pkg: Package dict from Cargo.lock.
            direct_deps: List of direct dependency names.

        Returns:
            Dependency object or None.
        """
        name = pkg.get("name", "")
        version = pkg.get("version", "")
        source = pkg.get("source", "")

        # Clean up source
        if source.startswith("registry+"):
            source = source.replace("registry+", "")

        return Dependency(
            name=name,
            version=version,
            source=source if source else "crates.io",
            is_direct=name in direct_deps,
            is_dev=False,
            dependencies=pkg.get("dependencies", []),
        )
