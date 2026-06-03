"""Parser for Go Modules go.sum files.

Handles the go.sum file format used by Go Modules.
go.sum contains checksums for all dependencies in the format:
    module@version hash_algorithm:hash_value
"""

import re
from typing import Dict, List, Optional, Tuple

from locklens.parsers import BaseParser, Dependency, ParseResult


class GoModParser(BaseParser):
    """Parser for Go Modules go.sum files.

    go.sum files contain lines in the format:
        module_path@version hash_algo:hash_value

    Each dependency may appear multiple times with different hash algorithms.
    This parser deduplicates entries and extracts module info.
    """

    file_type = "gomod"
    file_patterns = ["go.sum"]

    def parse(self, file_path: str) -> ParseResult:
        """Parse a go.sum file.

        Args:
            file_path: Path to the go.sum file.

        Returns:
            ParseResult with extracted dependencies.
        """
        content = self._read_file(file_path)
        result = ParseResult(
            lock_file_type=self.file_type,
            lock_file_path=file_path,
        )

        # Parse entries
        entries: Dict[str, Dict] = {}  # module -> {version, hashes}
        for line in content.split("\n"):
            line = line.strip()
            if not line or line.startswith("//"):
                continue

            entry = self._parse_line(line)
            if entry:
                module = entry["module"]
                version = entry["version"]
                key = f"{module}@{version}"

                if key not in entries:
                    entries[key] = {
                        "module": module,
                        "version": version,
                        "hashes": [],
                    }
                entries[key]["hashes"].append(entry["hash"])

        # Convert to dependencies
        for key, info in entries.items():
            dep = Dependency(
                name=info["module"],
                version=info["version"],
                source="go modules",
                is_direct=False,  # go.sum doesn't distinguish
                is_dev=False,
            )
            result.dependencies.append(dep)

        return result

    def _parse_line(self, line: str) -> Optional[Dict]:
        """Parse a single go.sum line.

        Format: module@version hash_algo:hash_value

        Args:
            line: A single line from go.sum.

        Returns:
            Dict with module, version, and hash, or None.
        """
        # Match: module@version hash_algo:hash
        match = re.match(
            r'^([a-zA-Z0-9._/-]+)@([vV]?[\d][\w.*+-]*)\s+(\w+:\S+)',
            line,
        )
        if not match:
            return None

        return {
            "module": match.group(1),
            "version": match.group(2),
            "hash": match.group(3),
        }
