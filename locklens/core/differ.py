"""Lock file diff comparison.

Compares two lock files and reports differences in dependencies,
versions, and other attributes.
"""

from collections import defaultdict
from typing import Dict, List, Optional, Tuple

from locklens.parsers import Dependency, ParseResult
from locklens.utils import colors


class DiffEntry:
    """Represents a single difference between two lock files.

    Attributes:
        name: Dependency name.
        change_type: Type of change ('added', 'removed', 'updated', 'downgraded').
        old_version: Version in the first file (empty if added).
        new_version: Version in the second file (empty if removed).
        source: Dependency source/registry.
    """

    def __init__(
        self,
        name: str,
        change_type: str,
        old_version: str = "",
        new_version: str = "",
        source: str = "",
    ):
        """Initialize diff entry.

        Args:
            name: Dependency name.
            change_type: One of 'added', 'removed', 'updated', 'downgraded'.
            old_version: Version in file 1.
            new_version: Version in file 2.
            source: Dependency source.
        """
        self.name = name
        self.change_type = change_type
        self.old_version = old_version
        self.new_version = new_version
        self.source = source

    def to_dict(self) -> Dict[str, str]:
        """Convert to dictionary.

        Returns:
            Dict representation.
        """
        return {
            "name": self.name,
            "change_type": self.change_type,
            "old_version": self.old_version,
            "new_version": self.new_version,
            "source": self.source,
        }


class DiffResult:
    """Result of comparing two lock files.

    Attributes:
        file1: Path to the first lock file.
        file2: Path to the second lock file.
        entries: List of diff entries.
    """

    def __init__(self, file1: str, file2: str):
        """Initialize diff result.

        Args:
            file1: Path to first lock file.
            file2: Path to second lock file.
        """
        self.file1 = file1
        self.file2 = file2
        self.entries: List[DiffEntry] = []

    @property
    def added(self) -> List[DiffEntry]:
        """Dependencies added in file 2."""
        return [e for e in self.entries if e.change_type == "added"]

    @property
    def removed(self) -> List[DiffEntry]:
        """Dependencies removed from file 1."""
        return [e for e in self.entries if e.change_type == "removed"]

    @property
    def updated(self) -> List[DiffEntry]:
        """Dependencies with version updates."""
        return [e for e in self.entries if e.change_type == "updated"]

    @property
    def downgraded(self) -> List[DiffEntry]:
        """Dependencies with version downgrades."""
        return [e for e in self.entries if e.change_type == "downgraded"]

    @property
    def has_changes(self) -> bool:
        """Whether any differences were found."""
        return len(self.entries) > 0

    def to_dict(self) -> Dict[str, object]:
        """Convert to dictionary.

        Returns:
            Dict representation.
        """
        return {
            "file1": self.file1,
            "file2": self.file2,
            "total_changes": len(self.entries),
            "added": len(self.added),
            "removed": len(self.removed),
            "updated": len(self.updated),
            "downgraded": len(self.downgraded),
            "entries": [e.to_dict() for e in self.entries],
        }


class LockFileDiffer:
    """Compares two lock files and identifies differences.

    Supports comparing lock files of the same or different types.
    """

    def __init__(self, result1: ParseResult, result2: ParseResult):
        """Initialize differ with two parse results.

        Args:
            result1: ParseResult from the first lock file.
            result2: ParseResult from the second lock file.
        """
        self.result1 = result1
        self.result2 = result2

    def compare(self) -> DiffResult:
        """Compare the two lock files.

        Returns:
            DiffResult with all identified differences.
        """
        diff = DiffResult(self.result1.lock_file_path, self.result2.lock_file_path)

        # Build name->version maps
        deps1: Dict[str, Tuple[str, str]] = {}  # name -> (version, source)
        deps2: Dict[str, Tuple[str, str]] = {}

        for dep in self.result1.dependencies:
            deps1[dep.name.lower()] = (dep.version, dep.source)

        for dep in self.result2.dependencies:
            deps2[dep.name.lower()] = (dep.version, dep.source)

        # Find added dependencies
        for name, (version, source) in deps2.items():
            if name not in deps1:
                diff.entries.append(DiffEntry(
                    name=name,
                    change_type="added",
                    new_version=version,
                    source=source,
                ))

        # Find removed dependencies
        for name, (version, source) in deps1.items():
            if name not in deps2:
                diff.entries.append(DiffEntry(
                    name=name,
                    change_type="removed",
                    old_version=version,
                    source=source,
                ))

        # Find version changes
        common_names = set(deps1.keys()) & set(deps2.keys())
        for name in common_names:
            v1, s1 = deps1[name]
            v2, s2 = deps2[name]

            if v1 != v2:
                # Determine if update or downgrade
                comparison = self._compare_versions(v1, v2)
                change_type = "updated" if comparison <= 0 else "downgraded"

                diff.entries.append(DiffEntry(
                    name=name,
                    change_type=change_type,
                    old_version=v1,
                    new_version=v2,
                    source=s2 or s1,
                ))

        return diff

    def _compare_versions(self, v1: str, v2: str) -> int:
        """Compare two version strings.

        Uses a simple version comparison that handles common patterns
        like semver (1.2.3), date-based versions, and pre-release tags.

        Args:
            v1: First version string.
            v2: Second version string.

        Returns:
            Negative if v1 < v2, 0 if equal, positive if v1 > v2.
        """
        # Normalize versions
        v1 = v1.lstrip("vV= ")
        v2 = v2.lstrip("vV= ")

        # Try numeric comparison
        parts1 = v1.split(".")
        parts2 = v2.split(".")

        max_len = max(len(parts1), len(parts2))
        for i in range(max_len):
            p1 = parts1[i] if i < len(parts1) else "0"
            p2 = parts2[i] if i < len(parts2) else "0"

            # Extract leading numeric part
            num1 = self._extract_number(p1)
            num2 = self._extract_number(p2)

            if num1 is not None and num2 is not None:
                if num1 != num2:
                    return num1 - num2
            else:
                # Fall back to string comparison
                if p1 != p2:
                    return -1 if p1 < p2 else 1

        return 0

    def _extract_number(self, s: str) -> Optional[int]:
        """Extract leading numeric value from a version part.

        Args:
            s: Version part string.

        Returns:
            Integer value or None if not numeric.
        """
        match = ""
        for ch in s:
            if ch.isdigit():
                match += ch
            else:
                break
        if match:
            return int(match)
        return None

    def print_diff(self, diff: DiffResult) -> None:
        """Print a formatted diff report to the terminal.

        Args:
            diff: The diff result to display.
        """
        print()
        print(f"  {colors.icon('diff')} {colors.bold('Lock File Diff Comparison')}")
        print(f"  {colors.icon('dash') * 50}")
        print()
        print(f"  {colors.dim('File 1:')} {diff.file1}")
        print(f"  {colors.dim('File 2:')} {diff.file2}")
        print()

        if not diff.has_changes:
            print(f"  {colors.icon('ok')} {colors.green('No differences found!')}")
            print()
            return

        # Summary
        print(f"  {colors.icon('bullet')} Total changes: {len(diff.entries)}")
        if diff.added:
            print(f"  {colors.icon('bullet')} Added: {colors.green(str(len(diff.added)))}")
        if diff.removed:
            print(f"  {colors.icon('bullet')} Removed: {colors.red(str(len(diff.removed)))}")
        if diff.updated:
            print(f"  {colors.icon('bullet')} Updated: {colors.blue(str(len(diff.updated)))}")
        if diff.downgraded:
            print(f"  {colors.icon('bullet')} Downgraded: {colors.yellow(str(len(diff.downgraded)))}")
        print()

        # Changes table
        headers = ["Change", "Package", "Old Version", "New Version"]
        rows = []
        for entry in diff.entries:
            change_display = entry.change_type.upper()
            if entry.change_type == "added":
                change_display = f"+ {change_display}"
            elif entry.change_type == "removed":
                change_display = f"- {change_display}"

            rows.append([
                change_display,
                entry.name,
                entry.old_version or "-",
                entry.new_version or "-",
            ])

        colors.print_table(headers, rows)
        print()
