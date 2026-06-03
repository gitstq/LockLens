"""Dependency tree visualization.

Renders dependency trees in ASCII format for terminal display.
"""

import sys
from collections import defaultdict
from typing import Dict, List, Optional, Set

from locklens.parsers import Dependency, ParseResult
from locklens.utils import colors


class TreeVisualizer:
    """Visualizes dependency trees in ASCII format.

    Renders a hierarchical tree showing the relationship between
    direct and transitive dependencies.
    """

    def __init__(self, result: ParseResult):
        """Initialize visualizer with parse results.

        Args:
            result: The ParseResult to visualize.
        """
        self.result = result
        self._dep_map: Dict[str, Dependency] = {}
        self._children: Dict[str, List[str]] = defaultdict(list)
        self._visited: Set[str] = set()

        # Build lookup structures
        for dep in result.dependencies:
            self._dep_map[dep.name.lower()] = dep
            for child_name in dep.dependencies:
                self._children[dep.name.lower()].append(child_name.lower())

    def render(self, max_depth: int = 5, show_versions: bool = True) -> str:
        """Render the dependency tree as ASCII art.

        Args:
            max_depth: Maximum depth to render (prevents excessively deep trees).
            show_versions: Whether to show version numbers.

        Returns:
            String containing the ASCII tree representation.
        """
        lines: List[str] = []
        lines.append(f"\n{colors.icon('tree')} {colors.bold('Dependency Tree')}")
        lines.append(f"{colors.icon('dash') * 50}")
        lines.append("")

        # Get direct dependencies as roots
        roots = [d for d in self.result.dependencies if d.is_direct]

        if not roots:
            # If no direct deps marked, use all deps as roots
            roots = self.result.dependencies[:20]

        self._visited = set()

        for i, root in enumerate(roots):
            is_last = (i == len(roots) - 1)
            prefix = "  " if is_last else "  "
            connector = colors.icon("corner") if is_last else colors.icon("arrow")

            name = self._format_dep(root, show_versions)
            lines.append(f"  {connector} {name}")

            # Render children
            self._render_children(
                root.name, lines, prefix=prefix,
                depth=1, max_depth=max_depth,
                show_versions=show_versions,
            )

        lines.append("")
        return "\n".join(lines)

    def _render_children(
        self,
        parent_name: str,
        lines: List[str],
        prefix: str,
        depth: int,
        max_depth: int,
        show_versions: bool,
    ) -> None:
        """Recursively render child dependencies.

        Args:
            parent_name: Name of the parent dependency.
            lines: List to append rendered lines to.
            prefix: Current indentation prefix.
            depth: Current tree depth.
            max_depth: Maximum allowed depth.
            show_versions: Whether to show versions.
        """
        if depth >= max_depth:
            return

        children = self._children.get(parent_name.lower(), [])
        # Deduplicate while preserving order
        seen = set()
        unique_children = []
        for child in children:
            if child not in seen:
                seen.add(child)
                unique_children.append(child)

        for i, child_name in enumerate(unique_children):
            is_last = (i == len(unique_children) - 1)

            # Build prefix
            if is_last:
                connector = colors.icon("corner")
                child_prefix = prefix + "    "
            else:
                connector = colors.icon("arrow")
                child_prefix = prefix + f"  {colors.icon('line')} "

            # Get dependency info
            dep = self._dep_map.get(child_name)
            if dep:
                name = self._format_dep(dep, show_versions)
                lines.append(f"{prefix}{connector} {name}")

                # Check for circular dependencies
                if child_name not in self._visited:
                    self._visited.add(child_name)
                    self._render_children(
                        dep.name, lines, child_prefix,
                        depth + 1, max_depth, show_versions,
                    )
            else:
                lines.append(f"{prefix}{connector} {child_name} (external)")

    def _format_dep(self, dep: Dependency, show_versions: bool) -> str:
        """Format a dependency for display.

        Args:
            dep: The dependency to format.
            show_versions: Whether to include version.

        Returns:
            Formatted string with colors.
        """
        name = dep.name
        if show_versions and dep.version:
            version_str = colors.dim(f"@{dep.version}")
            name = f"{name}{version_str}"

        if dep.is_dev:
            name = f"{name} {colors.dim('[dev]')}"

        if dep.license:
            name = f"{name} {colors.dim(f'({dep.license})')}"

        return name

    def print_tree(self, max_depth: int = 5, show_versions: bool = True) -> None:
        """Print the dependency tree to the terminal.

        Args:
            max_depth: Maximum depth to render.
            show_versions: Whether to show version numbers.
        """
        tree_str = self.render(max_depth, show_versions)
        print(tree_str)

    def render_flat(self) -> str:
        """Render a flat list of all dependencies.

        Returns:
            String with formatted flat list.
        """
        lines: List[str] = []
        lines.append(f"\n{colors.icon('package')} {colors.bold('All Dependencies')}")
        lines.append(f"{colors.icon('dash') * 50}")
        lines.append("")

        headers = ["Name", "Version", "Source", "License", "Direct", "Dev"]
        rows = []
        for dep in self.result.dependencies:
            rows.append([
                dep.name,
                dep.version or "-",
                dep.source or "-",
                dep.license or "-",
                colors.icon("ok") if dep.is_direct else "-",
                colors.icon("ok") if dep.is_dev else "-",
            ])

        # Use a simple table format
        col_widths = [30, 15, 15, 20, 8, 6]
        sep = "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"

        header_line = "|"
        for i, h in enumerate(headers):
            header_line += f" {h:<{col_widths[i]}} |"
        lines.append(sep)
        lines.append(header_line)
        lines.append(sep)

        for row in rows:
            line = "|"
            for i, cell in enumerate(row):
                text = str(cell)
                if len(text) > col_widths[i]:
                    text = text[: col_widths[i] - 3] + "..."
                line += f" {text:<{col_widths[i]}} |"
            lines.append(line)

        lines.append(sep)
        lines.append(f"\n  Total: {len(self.result.dependencies)} dependencies\n")
        return "\n".join(lines)

    def print_flat(self) -> None:
        """Print a flat list of all dependencies."""
        print(self.render_flat())
