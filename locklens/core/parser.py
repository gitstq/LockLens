"""Lock file parsing engine.

Provides the main entry point for parsing lock files.
Automatically detects the lock file type and dispatches to the appropriate parser.
"""

import os
from typing import Dict, List, Optional, Type

from locklens.parsers import BaseParser, ParseResult
from locklens.parsers.npm import NpmParser
from locklens.parsers.yarn import YarnParser
from locklens.parsers.pnpm import PnpmParser
from locklens.parsers.pip import PipParser
from locklens.parsers.pipenv import PipenvParser
from locklens.parsers.poetry import PoetryParser
from locklens.parsers.gem import GemParser
from locklens.parsers.cargo import CargoParser
from locklens.parsers.gomod import GoModParser
from locklens.parsers.composer import ComposerParser
from locklens.parsers.maven import MavenParser
from locklens.parsers.gradle import GradleParser


class ParserEngine:
    """Main parsing engine that detects and dispatches to the correct parser.

    Maintains a registry of all supported parsers and automatically selects
    the appropriate one based on the file name.
    """

    # Registry of all available parsers
    _parsers: Dict[str, Type[BaseParser]] = {}

    @classmethod
    def _init_parsers(cls) -> None:
        """Initialize the parser registry if not already done."""
        if cls._parsers:
            return

        parsers = [
            NpmParser,
            YarnParser,
            PnpmParser,
            PipParser,
            PipenvParser,
            PoetryParser,
            GemParser,
            CargoParser,
            GoModParser,
            ComposerParser,
            MavenParser,
            GradleParser,
        ]

        for parser_cls in parsers:
            instance = parser_cls()
            for pattern in instance.file_patterns:
                cls._parsers[pattern.lower()] = parser_cls

    @classmethod
    def parse(cls, file_path: str) -> ParseResult:
        """Parse a lock file, auto-detecting its type.

        Args:
            file_path: Path to the lock file.

        Returns:
            ParseResult with extracted dependencies.

        Raises:
            FileNotFoundError: If the file does not exist.
            ValueError: If the file type is not supported.
        """
        cls._init_parsers()

        basename = os.path.basename(file_path).lower()
        parser_cls = cls._parsers.get(basename)

        if not parser_cls:
            supported = ", ".join(sorted(cls._parsers.keys()))
            raise ValueError(
                f"Unsupported lock file format: {basename}\n"
                f"Supported formats: {supported}"
            )

        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        parser = parser_cls()
        return parser.parse(file_path)

    @classmethod
    def get_parser(cls, file_path: str) -> Optional[BaseParser]:
        """Get the appropriate parser instance for a file.

        Args:
            file_path: Path to the lock file.

        Returns:
            BaseParser instance or None if format not supported.
        """
        cls._init_parsers()

        basename = os.path.basename(file_path).lower()
        parser_cls = cls._parsers.get(basename)

        if parser_cls:
            return parser_cls()
        return None

    @classmethod
    def supported_formats(cls) -> Dict[str, str]:
        """Get a mapping of supported file patterns to parser types.

        Returns:
            Dict mapping file names to parser type names.
        """
        cls._init_parsers()

        result: Dict[str, str] = {}
        for pattern, parser_cls in sorted(cls._parsers.items()):
            instance = parser_cls()
            result[pattern] = instance.file_type
        return result

    @classmethod
    def scan_directory(cls, directory: str) -> List[ParseResult]:
        """Scan a directory for lock files and parse all found files.

        Args:
            directory: Path to the directory to scan.

        Returns:
            List of ParseResults for all found lock files.
        """
        cls._init_parsers()

        results: List[ParseResult] = []

        if not os.path.isdir(directory):
            raise FileNotFoundError(f"Directory not found: {directory}")

        for filename in os.listdir(directory):
            filepath = os.path.join(directory, filename)
            if os.path.isfile(filepath) and filename.lower() in cls._parsers:
                try:
                    result = cls.parse(filepath)
                    results.append(result)
                except Exception as e:
                    # Create an error result
                    from locklens.parsers import ParseResult
                    error_result = ParseResult(
                        lock_file_path=filepath,
                        lock_file_type=filename,
                    )
                    error_result.errors.append(str(e))
                    results.append(error_result)

        return results
