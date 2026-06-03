"""Parser for Pipfile.lock files.

Handles the Pipfile.lock JSON format used by pipenv.
Pipfile.lock contains dependencies in a JSON structure with hashes.
"""

import json
import os
from typing import Dict, List, Optional

from locklens.parsers import BaseParser, Dependency, ParseResult


class PipenvParser(BaseParser):
    """Parser for Pipfile.lock files.

    Handles the JSON-based Pipfile.lock format used by pipenv.
    """

    file_type = "pipenv"
    file_patterns = ["Pipfile.lock"]

    def parse(self, file_path: str) -> ParseResult:
        """Parse a Pipfile.lock file.

        Args:
            file_path: Path to the Pipfile.lock file.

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
        result.metadata["_meta"] = str(data.get("_meta", {}).get("hash", ""))
        if "requires" in data:
            python_version = data["requires"].get("python_version", "")
            result.metadata["python_version"] = python_version

        # Parse default (production) dependencies
        default_deps = data.get("default", {})
        for name, info in default_deps.items():
            if isinstance(info, dict):
                dep = self._parse_dep_entry(name, info, is_dev=False)
                if dep:
                    result.dependencies.append(dep)

        # Parse develop dependencies
        develop_deps = data.get("develop", {})
        for name, info in develop_deps.items():
            if isinstance(info, dict):
                dep = self._parse_dep_entry(name, info, is_dev=True)
                if dep:
                    result.dependencies.append(dep)

        return result

    def _parse_dep_entry(self, name: str, info: Dict, is_dev: bool) -> Optional[Dependency]:
        """Parse a single dependency entry from Pipfile.lock.

        Args:
            name: The dependency name.
            info: The dependency info dict (contains version, hashes, markers, etc.).
            is_dev: Whether this is a dev dependency.

        Returns:
            Dependency object or None.
        """
        version = info.get("version", "")
        # Clean version string (remove leading '==' if present)
        if version.startswith("=="):
            version = version[2:]

        source_info = info.get("source", {})
        source_url = source_info.get("url", "") if isinstance(source_info, dict) else ""
        source_name = source_info.get("name", "pypi") if isinstance(source_info, dict) else "pypi"

        # Extract markers
        markers = info.get("markers", "")

        dep = Dependency(
            name=name,
            version=version,
            source=source_url if source_url else source_name,
            is_direct=True,
            is_dev=is_dev,
        )

        if markers:
            dep.extras["markers"] = markers

        # Pipfile.lock doesn't include dependency trees
        dep.dependencies = []

        return dep
