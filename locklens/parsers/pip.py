"""Parser for pip requirements.txt files.

Handles standard pip requirements.txt format including:
- Simple package specifications (package==version)
- Version specifiers (>=, <=, ~=, !=, etc.)
- Extras (package[extra1,extra2]==version)
- URL-based packages
- VCS packages (git+, hg+, svn+, bzr+)
- Comments and line continuations
- Options (--index-url, --extra-index-url, etc.)
"""

import re
from typing import Dict, List, Optional, Tuple

from locklens.parsers import BaseParser, Dependency, ParseResult


class PipParser(BaseParser):
    """Parser for pip requirements.txt files.

    Supports standard pip requirement specification formats.
    """

    file_type = "pip"
    file_patterns = ["requirements.txt"]

    def parse(self, file_path: str) -> ParseResult:
        """Parse a pip requirements.txt file.

        Args:
            file_path: Path to the requirements.txt file.

        Returns:
            ParseResult with extracted dependencies.
        """
        content = self._read_file(file_path)
        result = ParseResult(
            lock_file_type=self.file_type,
            lock_file_path=file_path,
        )

        lines = self._preprocess_lines(content)

        for line in lines:
            dep = self._parse_line(line)
            if dep:
                result.dependencies.append(dep)

        return result

    def _preprocess_lines(self, content: str) -> List[str]:
        """Preprocess requirements.txt content into logical lines.

        Handles:
        - Line continuations (backslash at end of line)
        - Comments
        - Blank lines
        - Options lines

        Args:
            content: Raw file content.

        Returns:
            List of non-empty, non-comment, non-option lines.
        """
        lines = content.split("\n")
        processed: List[str] = []
        current_line = ""

        for line in lines:
            # Strip inline comments
            line = re.sub(r'(#.*)$', '', line)

            # Handle line continuation
            if line.rstrip().endswith("\\"):
                current_line += line.rstrip()[:-1]
                continue

            current_line += line
            stripped = current_line.strip()

            # Skip empty lines, comments, and options
            if stripped and not stripped.startswith("#") and not stripped.startswith("-"):
                processed.append(stripped)

            current_line = ""

        # Handle last line if it was being accumulated
        if current_line.strip():
            stripped = current_line.strip()
            if stripped and not stripped.startswith("#") and not stripped.startswith("-"):
                processed.append(stripped)

        return processed

    def _parse_line(self, line: str) -> Optional[Dependency]:
        """Parse a single requirement line into a Dependency.

        Args:
            line: A single requirement specification line.

        Returns:
            Dependency object or None if line is not a valid requirement.
        """
        line = line.strip()

        # Skip environment markers only
        if line.startswith(";"):
            return None

        # Split off environment markers
        env_marker = ""
        if ";" in line:
            parts = line.split(";", 1)
            line = parts[0].strip()
            env_marker = parts[1].strip()

        # Check for URL-based or VCS requirements
        url_match = re.match(
            r'^(git\+|hg\+|svn\+|bzr\+|http://|https://|file://)(.+)',
            line,
        )
        if url_match:
            return self._parse_url_requirement(line, url_match, env_marker)

        # Check for editable installs
        if line.startswith("-e"):
            return None

        # Parse standard package specification
        # Format: name[extras]==version or name>=version etc.
        match = re.match(
            r'^([a-zA-Z0-9]([a-zA-Z0-9._-]*[a-zA-Z0-9])?)'
            r'(\[([^\]]+)\])?'
            r'\s*([<>=!~]=?\s*[^\s;]+)?',
            line,
        )
        if not match:
            return None

        name = match.group(1)
        extras_str = match.group(4)
        version_spec = match.group(5)

        # Clean up version
        version = ""
        if version_spec:
            # Extract version number from spec like "==1.2.3" or ">=1.0"
            ver_match = re.search(r'(\d+\.\d+\.\d+[\w.]*)', version_spec)
            if ver_match:
                version = ver_match.group(1)
            else:
                version = version_spec.strip()

        # Parse extras
        extras: Dict[str, str] = {}
        if extras_str:
            for extra in extras_str.split(","):
                extras[extra.strip()] = ""

        return Dependency(
            name=name,
            version=version,
            source="pypi",
            is_direct=True,
            is_dev=False,
            extras=extras,
        )

    def _parse_url_requirement(
        self, line: str, url_match, env_marker: str
    ) -> Optional[Dependency]:
        """Parse a URL-based or VCS requirement.

        Args:
            line: The full requirement line.
            url_match: Regex match for the URL.
            env_marker: Environment marker string.

        Returns:
            Dependency object or None.
        """
        url = url_match.group(0)

        # Try to extract package name from egg fragment
        egg_match = re.search(r'#egg=([a-zA-Z0-9._-]+)', url)
        if egg_match:
            name = egg_match.group(1)
        else:
            # Try to extract from the URL path
            path_match = re.search(r'/([a-zA-Z0-9._-]+?)(?:[-.](?:tar|zip|git))', url)
            if path_match:
                name = path_match.group(1)
            else:
                name = url.split("/")[-1].split("@")[0]

        # Try to extract version from @version or #tag= syntax
        version = ""
        at_match = re.search(r'@v?(\d+\.\d+\.\d+[\w.]*)', url)
        if at_match:
            version = at_match.group(1)
        else:
            tag_match = re.search(r'#tag=v?(\d+\.\d+\.\d+[\w.]*)', url)
            if tag_match:
                version = tag_match.group(1)

        return Dependency(
            name=name,
            version=version,
            source=url,
            is_direct=True,
            is_dev=False,
        )
