"""Parser for PHP Composer composer.lock files.

Handles the composer.lock JSON format used by PHP's Composer package manager.
"""

import json
import os
from typing import Dict, List, Optional

from locklens.parsers import BaseParser, Dependency, ParseResult


class ComposerParser(BaseParser):
    """Parser for PHP Composer composer.lock files.

    Handles the JSON-based composer.lock format with package and
    package-dev sections.
    """

    file_type = "composer"
    file_patterns = ["composer.lock"]

    def parse(self, file_path: str) -> ParseResult:
        """Parse a composer.lock file.

        Args:
            file_path: Path to the composer.lock file.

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
        result.metadata["php"] = data.get("platform", {}).get("php", "unknown")
        if "plugin-api-version" in data:
            result.metadata["plugin_api_version"] = data["plugin-api-version"]

        # Parse production packages
        packages = data.get("packages", [])
        for pkg in packages:
            dep = self._parse_package(pkg, is_dev=False)
            if dep:
                result.dependencies.append(dep)

        # Parse dev packages
        dev_packages = data.get("packages-dev", [])
        for pkg in dev_packages:
            dep = self._parse_package(pkg, is_dev=True)
            if dep:
                result.dependencies.append(dep)

        return result

    def _parse_package(self, pkg: Dict, is_dev: bool) -> Optional[Dependency]:
        """Parse a single package entry from composer.lock.

        Args:
            pkg: Package dict from composer.lock.
            is_dev: Whether this is a dev dependency.

        Returns:
            Dependency object or None.
        """
        name = pkg.get("name", "")
        version = pkg.get("version", "")

        # Clean version (remove 'v' prefix)
        if version.startswith("v"):
            version = version[1:]

        source = pkg.get("source", {})
        dist = pkg.get("dist", {})

        # Determine source URL
        source_url = ""
        if isinstance(source, dict):
            source_url = source.get("url", "")
        elif isinstance(dist, dict):
            source_url = dist.get("url", "")

        # Extract license
        license_list = pkg.get("license", [])
        license_str = ""
        if isinstance(license_list, list):
            license_str = ", ".join(license_list)
        elif isinstance(license_list, str):
            license_str = license_list

        # Extract require (dependencies)
        require = pkg.get("require", {})
        dependencies: List[str] = []
        if isinstance(require, dict):
            dependencies = list(require.keys())
            # Filter out PHP and extension requirements
            dependencies = [
                d for d in dependencies
                if not d.startswith("php") and not d.startswith("ext-")
                and d != "lib-*"
            ]

        dep = Dependency(
            name=name,
            version=version,
            source="packagist" if not source_url else source_url,
            license=license_str,
            is_direct=True,
            is_dev=is_dev,
            dependencies=dependencies,
            resolved_url=source_url,
        )

        # Extract type
        pkg_type = pkg.get("type", "")
        if pkg_type:
            dep.extras["type"] = pkg_type

        # Extract autoload info
        autoload = pkg.get("autoload", {})
        if autoload:
            dep.extras["autoload"] = str(autoload)

        return dep
