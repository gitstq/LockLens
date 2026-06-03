"""Dependency analysis logic.

Provides analysis functions for dependency data including:
- Outdated dependency detection
- Duplicate dependency detection
- Dependency statistics and summaries
- License categorization
"""

import sys
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Tuple

from locklens.parsers import Dependency, ParseResult
from locklens.utils import colors
from locklens.utils.network import (
    fetch_crate_latest,
    fetch_go_latest,
    fetch_maven_latest,
    fetch_npm_latest,
    fetch_packagist_latest,
    fetch_pypi_latest,
    fetch_rubygems_latest,
)


class DependencyAnalyzer:
    """Analyzes dependency data to provide insights.

    Provides methods for detecting outdated dependencies, finding duplicates,
    computing statistics, and categorizing licenses.
    """

    def __init__(self, result: ParseResult):
        """Initialize analyzer with parse results.

        Args:
            result: The ParseResult to analyze.
        """
        self.result = result
        self._deps_by_name: Dict[str, List[Dependency]] = defaultdict(list)
        for dep in result.dependencies:
            self._deps_by_name[dep.name.lower()].append(dep)

    def get_statistics(self) -> Dict[str, object]:
        """Compute dependency statistics.

        Returns:
            Dict with statistics including total, direct, dev, transitive counts,
            and source distribution.
        """
        deps = self.result.dependencies
        sources = Counter(d.source for d in deps)
        licenses = Counter(d.license for d in deps if d.license)

        return {
            "total": len(deps),
            "direct": sum(1 for d in deps if d.is_direct),
            "dev": sum(1 for d in deps if d.is_dev),
            "transitive": sum(1 for d in deps if not d.is_direct),
            "unique_names": len(set(d.name for d in deps)),
            "with_license": sum(1 for d in deps if d.license),
            "without_license": sum(1 for d in deps if not d.license),
            "sources": dict(sources),
            "licenses": dict(licenses.most_common(10)),
        }

    def find_duplicates(self) -> List[Dict[str, object]]:
        """Find duplicate dependencies (same name, different versions).

        Returns:
            List of dicts with name, versions, and count.
        """
        duplicates = []
        for name, deps in self._deps_by_name.items():
            if len(deps) > 1:
                versions = list(set(d.version for d in deps))
                if len(versions) > 1:
                    duplicates.append({
                        "name": deps[0].name,
                        "versions": versions,
                        "count": len(deps),
                    })
        return duplicates

    def find_outdated(self, check_remote: bool = True) -> List[Dict[str, object]]:
        """Check for outdated dependencies.

        If check_remote is True, queries registry APIs for latest versions.
        Otherwise, only reports dependencies that have version info available.

        Args:
            check_remote: Whether to check remote registries.

        Returns:
            List of dicts with name, current_version, latest_version, source.
        """
        outdated = []
        seen = set()

        for dep in self.result.dependencies:
            if dep.name in seen:
                continue
            seen.add(dep.name)

            if not dep.version:
                continue

            latest = None
            if check_remote:
                latest = self._fetch_latest(dep)

            if latest and latest != dep.version:
                outdated.append({
                    "name": dep.name,
                    "current_version": dep.version,
                    "latest_version": latest,
                    "source": dep.source,
                    "update_available": True,
                })

        return outdated

    def _fetch_latest(self, dep: Dependency) -> Optional[str]:
        """Fetch the latest version for a dependency.

        Dispatches to the appropriate registry based on the dependency source.

        Args:
            dep: The dependency to check.

        Returns:
            Latest version string or None.
        """
        source = dep.source.lower()

        try:
            if source in ("npm", "yarn", "pnpm"):
                return fetch_npm_latest(dep.name)
            elif source == "pypi" or dep.source == "pypi":
                return fetch_pypi_latest(dep.name)
            elif source in ("rubygems", "ruby") or dep.source == "rubygems":
                return fetch_rubygems_latest(dep.name)
            elif source in ("crates.io", "cargo") or dep.source == "crates.io":
                return fetch_crate_latest(dep.name)
            elif source == "go modules":
                return fetch_go_latest(dep.name)
            elif source == "packagist" or "packagist" in source:
                return fetch_packagist_latest(dep.name)
            elif source == "maven central":
                # Try to extract group:artifact
                parts = dep.name.split(":")
                if len(parts) >= 2:
                    return fetch_maven_latest(parts[0], parts[1])
        except Exception:
            pass

        return None

    def categorize_licenses(self) -> Dict[str, List[str]]:
        """Categorize dependencies by license type.

        Categories:
        - permissive: MIT, Apache, BSD, ISC, etc.
        - copyleft: GPL, LGPL, AGPL, etc.
        - proprietary: No license or proprietary
        - unknown: Unknown license

        Returns:
            Dict mapping category to list of package names.
        """
        permissive = [
            "mit", "apache-2.0", "apache 2.0", "apache license, version 2.0",
            "bsd-2-clause", "bsd-3-clause", "isc", "0bsd", "x11",
            "unlicense", "cc0-1.0", "wtfpl", "zlib",
        ]
        copyleft = [
            "gpl-2.0", "gpl-3.0", "lgpl-2.0", "lgpl-3.0",
            "agpl-3.0", "gpl", "lgpl", "agpl",
            "gplv2", "gplv3", "lgplv2", "lgplv3",
        ]

        categories: Dict[str, List[str]] = {
            "permissive": [],
            "copyleft": [],
            "proprietary": [],
            "unknown": [],
        }

        for dep in self.result.dependencies:
            lic = dep.license.lower().strip() if dep.license else ""

            if not lic:
                categories["unknown"].append(dep.name)
            elif any(p in lic for p in permissive):
                categories["permissive"].append(dep.name)
            elif any(c in lic for c in copyleft):
                categories["copyleft"].append(dep.name)
            else:
                categories["unknown"].append(dep.name)

        return categories

    def get_dependency_tree(self) -> Dict[str, List[str]]:
        """Build a dependency tree structure.

        Returns:
            Dict mapping dependency names to their child dependency names.
        """
        tree: Dict[str, List[str]] = {}
        for dep in self.result.dependencies:
            if dep.dependencies:
                tree[dep.name] = dep.dependencies
        return tree

    def print_summary(self) -> None:
        """Print a formatted summary of the analysis to the terminal."""
        stats = self.get_statistics()

        print()
        print(f"  {colors.icon('lock')} {colors.bold('Dependency Analysis Summary')}")
        print(f"  {colors.icon('dash') * 40}")
        colors.print_summary("Lock File Type", stats["total"], colors.cyan)
        colors.print_summary("Total Dependencies", str(stats["total"]), colors.green)
        colors.print_summary("Direct Dependencies", str(stats["direct"]), colors.blue)
        colors.print_summary("Dev Dependencies", str(stats["dev"]), colors.yellow)
        colors.print_summary("Transitive Dependencies", str(stats["transitive"]), colors.dim)
        colors.print_summary("Unique Packages", str(stats["unique_names"]), colors.green)
        colors.print_summary(
            "With License", str(stats["with_license"]), colors.green
        )
        colors.print_summary(
            "Without License", str(stats["without_license"]), colors.yellow
        )

        # Source distribution
        if stats["sources"]:
            print()
            print(f"  {colors.icon('bullet')} Sources:")
            for source, count in sorted(stats["sources"].items()):
                print(f"    {colors.icon('bullet')} {source}: {count}")

        # Top licenses
        if stats["licenses"]:
            print()
            print(f"  {colors.icon('bullet')} Top Licenses:")
            for lic, count in stats["licenses"].items():
                print(f"    {colors.icon('bullet')} {lic}: {count}")

        print()
