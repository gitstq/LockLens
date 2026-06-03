"""Parser for npm package-lock.json files.

Handles npm lockfile format v1, v2, and v3.
Extracts dependency names, versions, sources, and dependency relationships.
"""

import json
import os
from typing import Dict, List, Optional

from locklens.parsers import BaseParser, Dependency, ParseResult


class NpmParser(BaseParser):
    """Parser for npm package-lock.json files.

    Supports lockfile versions 1, 2, and 3.
    """

    file_type = "npm"
    file_patterns = ["package-lock.json"]

    def parse(self, file_path: str) -> ParseResult:
        """Parse an npm package-lock.json file.

        Args:
            file_path: Path to the package-lock.json file.

        Returns:
            ParseResult with extracted dependencies.
        """
        content = self._read_file(file_path)
        result = ParseResult(
            lock_file_type=self.file_type,
            lock_file_path=os.path.abspath(file_path),
        )

        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            result.errors.append(f"Invalid JSON: {e}")
            return result

        # Extract metadata
        lockfile_version = data.get("lockfileVersion", 1)
        result.metadata["lockfileVersion"] = str(lockfile_version)
        result.metadata["node"] = data.get("node", "unknown")
        result.metadata["npm"] = data.get("npm", "unknown")

        # Get direct dependencies from package section
        direct_deps: List[str] = []
        if "packages" in data and "" in data["packages"]:
            pkg = data["packages"][""]
            direct_deps = list(pkg.get("dependencies", {}).keys()) + \
                          list(pkg.get("devDependencies", {}).keys())
        elif "dependencies" in data:
            direct_deps = list(data["dependencies"].keys())

        # Parse dependencies based on lockfile version
        if lockfile_version >= 2:
            self._parse_v2_v3(data, direct_deps, result)
        else:
            self._parse_v1(data, direct_deps, result)

        return result

    def _parse_v1(self, data: Dict, direct_deps: List[str], result: ParseResult) -> None:
        """Parse lockfile version 1 format.

        Args:
            data: Parsed JSON data.
            direct_deps: List of direct dependency names.
            result: ParseResult to populate.
        """
        dependencies = data.get("dependencies", {})
        self._extract_deps_v1(dependencies, direct_deps, result, is_dev=False)

    def _extract_deps_v1(
        self,
        deps: Dict,
        direct_deps: List[str],
        result: ParseResult,
        is_dev: bool = False,
    ) -> None:
        """Recursively extract dependencies from v1 format.

        Args:
            deps: Dependencies dict from lockfile.
            direct_deps: List of direct dependency names.
            result: ParseResult to populate.
            is_dev: Whether these are dev dependencies.
        """
        for name, info in deps.items():
            if not isinstance(info, dict):
                continue

            version = info.get("version", "")
            resolved = info.get("resolved", "")
            dev = info.get("dev", is_dev)

            dep = Dependency(
                name=name,
                version=version,
                source="npm",
                resolved_url=resolved,
                is_direct=name in direct_deps,
                is_dev=dev,
            )

            # Extract child dependencies
            child_deps = list(info.get("requires", {}).keys())
            if not child_deps:
                child_deps = list(info.get("dependencies", {}).keys())
            dep.dependencies = child_deps

            # Extract license if available
            if "license" in info:
                lic = info["license"]
                if isinstance(lic, dict):
                    dep.license = lic.get("type", "Unknown")
                else:
                    dep.license = str(lic)

            result.dependencies.append(dep)

            # Recurse into nested dependencies
            if "dependencies" in info and isinstance(info["dependencies"], dict):
                self._extract_deps_v1(
                    info["dependencies"], direct_deps, result, is_dev=dev
                )

    def _parse_v2_v3(self, data: Dict, direct_deps: List[str], result: ParseResult) -> None:
        """Parse lockfile version 2 and 3 format.

        Args:
            data: Parsed JSON data.
            direct_deps: List of direct dependency names.
            result: ParseResult to populate.
        """
        packages = data.get("packages", {})
        if not packages:
            return

        for pkg_path, info in packages.items():
            if not isinstance(info, dict):
                continue

            # Skip the root package (empty path)
            if pkg_path == "":
                continue

            # Extract name and version from path
            name = pkg_path.split("node_modules/")[-1] if "node_modules/" in pkg_path else pkg_path
            # Handle scoped packages
            if name.startswith("@"):
                parts = name.split("/")
                if len(parts) >= 2:
                    name = f"{parts[0]}/{parts[1]}"

            version = info.get("version", "")
            resolved = info.get("resolved", "")
            dev = info.get("dev", False)

            dep = Dependency(
                name=name,
                version=version,
                source="npm",
                resolved_url=resolved,
                is_direct=name in direct_deps,
                is_dev=dev,
            )

            # Extract child dependencies
            dep.dependencies = list(info.get("dependencies", {}).keys())

            # Extract license
            if "license" in info:
                lic = info["license"]
                if isinstance(lic, dict):
                    dep.license = lic.get("type", "Unknown")
                else:
                    dep.license = str(lic)
            elif "licenseText" in info:
                dep.license = "See licenseText"

            result.dependencies.append(dep)
