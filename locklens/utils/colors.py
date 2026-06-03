"""Terminal color helpers for beautiful CLI output.

Provides ANSI color codes and helper functions for colored terminal output.
Supports automatic color detection based on terminal capabilities.
"""

import os
import sys
from typing import Optional


class Colors:
    """ANSI color code constants for terminal output.

    Attributes:
        RESET: Reset all formatting
        BOLD: Bold text
        DIM: Dimmed text
        UNDERLINE: Underlined text
        RED/GREEN/YELLOW/BLUE/MAGENTA/CYAN/WHITE: Foreground colors
        BG_RED/BG_GREEN/BG_YELLOW: Background colors
    """

    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    UNDERLINE = "\033[4m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"

    # Emoji icons for CLI output
    ICONS = {
        "ok": "\u2713",           # checkmark
        "fail": "\u2717",         # cross mark
        "warn": "\u26a0",         # warning
        "info": "\u2139",         # info
        "lock": "\U0001f512",     # lock
        "package": "\U0001f4e6",  # package
        "scan": "\U0001f50d",    # magnifying glass
        "tree": "\U0001f332",     # tree
        "shield": "\U0001f6e1",   # shield
        "doc": "\U0001f4c4",      # page
        "diff": "\u2194",         # left right arrow
        "star": "\u2b50",         # star
        "bullet": "\u2022",       # bullet
        "arrow": "\u251c",         # box drawing
        "corner": "\u2514",       # box drawing corner
        "line": "\u2502",          # box drawing line
        "dash": "\u2500",          # box drawing dash
        "spinner_chars": ["\u2807", "\u2839", "\u2838", "\u2834", "\u2826", "\u2827", "\u2807", "\u280f"],
    }

    @classmethod
    def supports_color(cls) -> bool:
        """Check if the current terminal supports color output.

        Returns:
            True if terminal supports ANSI colors, False otherwise.
        """
        if os.environ.get("NO_COLOR"):
            return False
        if os.environ.get("FORCE_COLOR"):
            return True
        if not hasattr(sys.stdout, "isatty"):
            return False
        if not sys.stdout.isatty():
            return False
        # Windows supports ANSI colors since Windows 10
        if sys.platform == "win32":
            return os.environ.get("ANSICON") is not None or "WT_SESSION" in os.environ
        return True

    @classmethod
    def enabled(cls) -> bool:
        """Check if colors are enabled in the current environment.

        Returns:
            True if colors should be used.
        """
        return cls.supports_color()


def style(text: str, color: str, bold: bool = False, dim: bool = False) -> str:
    """Apply color styling to text.

    Args:
        text: The text to style.
        color: ANSI color code string (e.g., Colors.RED).
        bold: Whether to apply bold formatting.
        dim: Whether to apply dim formatting.

    Returns:
        Styled text string with ANSI codes, or plain text if colors disabled.
    """
    if not Colors.enabled():
        return text
    parts = []
    if bold:
        parts.append(Colors.BOLD)
    if dim:
        parts.append(Colors.DIM)
    parts.append(color)
    parts.append(text)
    parts.append(Colors.RESET)
    return "".join(parts)


def red(text: str, bold: bool = False) -> str:
    """Return text styled in red."""
    return style(text, Colors.RED, bold=bold)


def green(text: str, bold: bool = False) -> str:
    """Return text styled in green."""
    return style(text, Colors.GREEN, bold=bold)


def yellow(text: str, bold: bool = False) -> str:
    """Return text styled in yellow."""
    return style(text, Colors.YELLOW, bold=bold)


def blue(text: str, bold: bool = False) -> str:
    """Return text styled in blue."""
    return style(text, Colors.BLUE, bold=bold)


def magenta(text: str, bold: bool = False) -> str:
    """Return text styled in magenta."""
    return style(text, Colors.MAGENTA, bold=bold)


def cyan(text: str, bold: bool = False) -> str:
    """Return text styled in cyan."""
    return style(text, Colors.CYAN, bold=bold)


def dim(text: str) -> str:
    """Return text styled as dimmed."""
    return style(text, Colors.DIM)


def bold(text: str) -> str:
    """Return text styled as bold."""
    return style(text, Colors.BOLD)


def icon(name: str) -> str:
    """Get an emoji icon by name.

    Args:
        name: Icon name from Colors.ICONS dict.

    Returns:
        The emoji character, or a plain text fallback.
    """
    if not Colors.enabled():
        fallbacks = {
            "ok": "[OK]",
            "fail": "[FAIL]",
            "warn": "[WARN]",
            "info": "[INFO]",
            "lock": "[LOCK]",
            "package": "[PKG]",
            "scan": "[SCAN]",
            "tree": "[TREE]",
            "shield": "[SHIELD]",
            "doc": "[DOC]",
            "diff": "[DIFF]",
            "star": "*",
            "bullet": "*",
            "arrow": "|--",
            "corner": "`--",
            "line": "|",
            "dash": "-",
        }
        return fallbacks.get(name, "?")
    return Colors.ICONS.get(name, "?")


class Spinner:
    """A simple terminal spinner for progress indication.

    Usage:
        with Spinner("Analyzing..."):
            do_work()
    """

    def __init__(self, message: str = "Loading..."):
        """Initialize spinner.

        Args:
            message: The message to display alongside the spinner.
        """
        self.message = message
        self._running = False
        self._step = 0

    def __enter__(self) -> "Spinner":
        """Start the spinner animation."""
        self._running = True
        self._tick()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Stop the spinner animation and clear the line."""
        self._running = False
        # Clear the line
        sys.stdout.write("\r\033[K")
        sys.stdout.flush()

    def _tick(self) -> None:
        """Advance the spinner by one frame."""
        if not self._running:
            return
        chars = Colors.ICONS.get("spinner_chars", ["-", "\\", "|", "/"])
        char = chars[self._step % len(chars)]
        sys.stdout.write(f"\r{char} {self.message}")
        sys.stdout.flush()
        self._step += 1
        # Schedule next tick (non-blocking)
        if self._running:
            try:
                import threading
                timer = threading.Timer(0.1, self._tick)
                timer.daemon = True
                timer.start()
            except Exception:
                pass


def print_table(headers: list, rows: list, max_col_width: int = 50) -> None:
    """Print a formatted table to the terminal.

    Args:
        headers: List of column header strings.
        rows: List of row data (each row is a list of strings).
        max_col_width: Maximum width for any column.
    """
    if not rows:
        return

    # Calculate column widths
    col_widths = []
    for i, header in enumerate(headers):
        max_w = len(header)
        for row in rows:
            if i < len(row):
                cell = str(row[i])
                max_w = max(max_w, min(len(cell), max_col_width))
        col_widths.append(max_w)

    # Build separator line
    sep = "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"

    # Print header
    header_line = "|"
    for i, h in enumerate(headers):
        header_line += f" {h:<{col_widths[i]}} |"
    print(sep)
    print(header_line)
    print(sep)

    # Print rows
    for row in rows:
        line = "|"
        for i, cell in enumerate(row):
            text = str(cell)
            if len(text) > max_col_width:
                text = text[: max_col_width - 3] + "..."
            line += f" {text:<{col_widths[i]}} |"
        print(line)

    print(sep)


def print_summary(label: str, value: str, color_fn=None) -> None:
    """Print a summary key-value pair.

    Args:
        label: The label text.
        value: The value text.
        color_fn: Optional color function to apply to the value.
    """
    if color_fn:
        print(f"  {icon('bullet')} {label}: {color_fn(value)}")
    else:
        print(f"  {icon('bullet')} {label}: {value}")
