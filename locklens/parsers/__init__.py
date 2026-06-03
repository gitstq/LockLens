"""Parser module for locklens.

Provides the base parser interface and unified data structures.
"""

import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Dependency:
    """Represents a single dependency entry.

    Attributes:
        name: The package/dependency name.
        version: The version string.
        source: The registry or source URL (e.g., 'npm', 'pypi', 'crates.io').
        license: The license identifier string.
        dependencies: List of child dependency names.
        is_direct: Whether this is a direct (top-level) dependency.
        is_dev: Whether this is a development-only dependency.
        extras: Optional dict of extra features/environments.
        resolved_url: Optional resolved URL for the package source.
    """

    name: str
    version: str
    source: str = ""
    license: str = ""
    dependencies: List[str] = field(default_factory=list)
    is_direct: bool = True
    is_dev: bool = False
    extras: Dict[str, str] = field(default_factory=dict)
    resolved_url: str = ""

    def to_dict(self) -> Dict[str, object]:
        """Convert dependency to dictionary representation.

        Returns:
            Dictionary with all dependency fields.
        """
        return {
            "name": self.name,
            "version": self.version,
            "source": self.source,
            "license": self.license,
            "dependencies": self.dependencies,
            "is_direct": self.is_direct,
            "is_dev": self.is_dev,
            "extras": self.extras,
            "resolved_url": self.resolved_url,
        }


@dataclass
class ParseResult:
    """Result of parsing a lock file.

    Attributes:
        dependencies: List of all parsed Dependency objects.
        lock_file_type: The type of lock file parsed (e.g., 'npm', 'yarn').
        lock_file_path: The path to the lock file that was parsed.
        metadata: Additional metadata about the lock file.
        errors: List of error messages encountered during parsing.
    """

    dependencies: List[Dependency] = field(default_factory=list)
    lock_file_type: str = ""
    lock_file_path: str = ""
    metadata: Dict[str, str] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, object]:
        """Convert parse result to dictionary representation.

        Returns:
            Dictionary with all result fields.
        """
        return {
            "lock_file_type": self.lock_file_type,
            "lock_file_path": self.lock_file_path,
            "metadata": self.metadata,
            "dependencies": [d.to_dict() for d in self.dependencies],
            "errors": self.errors,
        }

    @property
    def total_count(self) -> int:
        """Total number of dependencies parsed."""
        return len(self.dependencies)

    @property
    def direct_count(self) -> int:
        """Number of direct (top-level) dependencies."""
        return sum(1 for d in self.dependencies if d.is_direct)

    @property
    def dev_count(self) -> int:
        """Number of development dependencies."""
        return sum(1 for d in self.dependencies if d.is_dev)

    @property
    def has_errors(self) -> bool:
        """Whether any errors occurred during parsing."""
        return len(self.errors) > 0


class BaseParser:
    """Base class for all lock file parsers.

    Subclasses must implement the parse() method and set the file_type attribute.
    """

    file_type: str = "unknown"
    file_patterns: List[str] = []

    def parse(self, file_path: str) -> ParseResult:
        """Parse a lock file and return structured dependency data.

        Args:
            file_path: Absolute or relative path to the lock file.

        Returns:
            ParseResult containing all extracted dependencies.

        Raises:
            FileNotFoundError: If the lock file does not exist.
            ValueError: If the file is not a valid lock file of this type.
        """
        raise NotImplementedError("Subclasses must implement parse()")

    def can_parse(self, file_path: str) -> bool:
        """Check if this parser can handle the given file.

        Args:
            file_path: Path to the lock file.

        Returns:
            True if this parser can parse the file.
        """
        basename = os.path.basename(file_path).lower()
        return basename in self.file_patterns

    def _read_file(self, file_path: str) -> str:
        """Read file contents as text.

        Args:
            file_path: Path to the file.

        Returns:
            File contents as string.

        Raises:
            FileNotFoundError: If file does not exist.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Lock file not found: {file_path}")
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()


__all__ = ["Dependency", "ParseResult", "BaseParser"]
