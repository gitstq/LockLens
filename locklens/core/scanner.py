"""Security vulnerability scanner.

Checks dependencies against known vulnerability databases
using HTTP requests to public APIs (OSV.dev, npm audit, etc.).
"""

import sys
from collections import Counter, defaultdict
from typing import Dict, List, Optional

from locklens.parsers import Dependency, ParseResult
from locklens.utils import colors
from locklens.utils.network import check_osv_vulnerability


# Mapping from lock file types to OSV ecosystem names
ECOSYSTEM_MAP = {
    "npm": "npm",
    "yarn": "npm",
    "pnpm": "npm",
    "pip": "PyPI",
    "pipenv": "PyPI",
    "poetry": "PyPI",
    "gem": "RubyGems",
    "cargo": "crates.io",
    "gomod": "Go",
    "composer": "Packagist",
    "maven": "Maven",
    "gradle": "Maven",
}

# Severity levels and their display order
SEVERITY_ORDER = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN"]


class Vulnerability:
    """Represents a security vulnerability.

    Attributes:
        id: Vulnerability identifier (e.g., CVE-2021-1234).
        severity: Severity level (CRITICAL, HIGH, MEDIUM, LOW, UNKNOWN).
        title: Short description of the vulnerability.
        package_name: Affected package name.
        package_version: Affected package version.
        url: URL with more details.
    """

    def __init__(
        self,
        id: str,
        severity: str,
        title: str,
        package_name: str,
        package_version: str,
        url: str = "",
    ):
        """Initialize vulnerability.

        Args:
            id: Vulnerability ID.
            severity: Severity level.
            title: Description.
            package_name: Affected package.
            package_version: Affected version.
            url: Details URL.
        """
        self.id = id
        self.severity = severity.upper()
        self.title = title
        self.package_name = package_name
        self.package_version = package_version
        self.url = url

    def to_dict(self) -> Dict[str, str]:
        """Convert to dictionary.

        Returns:
            Dict representation.
        """
        return {
            "id": self.id,
            "severity": self.severity,
            "title": self.title,
            "package_name": self.package_name,
            "package_version": self.package_version,
            "url": self.url,
        }


class ScanResult:
    """Result of a security scan.

    Attributes:
        vulnerabilities: List of found vulnerabilities.
        scanned_count: Number of packages scanned.
        affected_count: Number of packages with vulnerabilities.
    """

    def __init__(self):
        """Initialize scan result."""
        self.vulnerabilities: List[Vulnerability] = []
        self.scanned_count: int = 0
        self.affected_count: int = 0

    @property
    def total(self) -> int:
        """Total number of vulnerabilities found."""
        return len(self.vulnerabilities)

    @property
    def critical_count(self) -> int:
        """Number of critical vulnerabilities."""
        return sum(1 for v in self.vulnerabilities if v.severity == "CRITICAL")

    @property
    def high_count(self) -> int:
        """Number of high severity vulnerabilities."""
        return sum(1 for v in self.vulnerabilities if v.severity == "HIGH")

    @property
    def medium_count(self) -> int:
        """Number of medium severity vulnerabilities."""
        return sum(1 for v in self.vulnerabilities if v.severity == "MEDIUM")

    @property
    def low_count(self) -> int:
        """Number of low severity vulnerabilities."""
        return sum(1 for v in self.vulnerabilities if v.severity == "LOW")

    @property
    def is_clean(self) -> bool:
        """Whether no vulnerabilities were found."""
        return self.total == 0

    def to_dict(self) -> Dict[str, object]:
        """Convert to dictionary.

        Returns:
            Dict representation.
        """
        return {
            "scanned_count": self.scanned_count,
            "affected_count": self.affected_count,
            "total_vulnerabilities": self.total,
            "critical": self.critical_count,
            "high": self.high_count,
            "medium": self.medium_count,
            "low": self.low_count,
            "vulnerabilities": [v.to_dict() for v in self.vulnerabilities],
        }


class SecurityScanner:
    """Scans dependencies for known security vulnerabilities.

    Uses the OSV.dev API to check packages against multiple vulnerability
    databases including NVD, GitHub Security Advisories, and more.
    """

    def __init__(self, result: ParseResult):
        """Initialize scanner with parse results.

        Args:
            result: The ParseResult to scan.
        """
        self.result = result
        self.ecosystem = ECOSYSTEM_MAP.get(result.lock_file_type, "")

    def scan(self, verbose: bool = False) -> ScanResult:
        """Perform security vulnerability scan.

        Checks each unique dependency against the OSV.dev database.

        Args:
            verbose: Whether to print progress for each package.

        Returns:
            ScanResult with all found vulnerabilities.
        """
        scan_result = ScanResult()
        seen_packages: set = set()

        for dep in self.result.dependencies:
            # Skip duplicates
            if dep.name in seen_packages:
                continue
            seen_packages.add(dep.name)

            scan_result.scanned_count += 1

            if verbose:
                sys.stdout.write(
                    f"\r  Scanning {colors.cyan(dep.name)}@{dep.version}..."
                )
                sys.stdout.flush()

            # Check against OSV.dev
            vulns = check_osv_vulnerability(
                dep.name, dep.version, self.ecosystem
            )

            if vulns:
                scan_result.affected_count += 1
                for v in vulns:
                    vulnerability = Vulnerability(
                        id=v.get("id", ""),
                        severity=v.get("severity", "UNKNOWN"),
                        title=v.get("summary", "Unknown vulnerability"),
                        package_name=dep.name,
                        package_version=dep.version,
                        url=v.get("url", ""),
                    )
                    scan_result.vulnerabilities.append(vulnerability)

        if verbose:
            sys.stdout.write("\r" + " " * 60 + "\r")
            sys.stdout.flush()

        return scan_result

    def print_report(self, scan_result: ScanResult) -> None:
        """Print a formatted security scan report to the terminal.

        Args:
            scan_result: The scan result to display.
        """
        print()
        print(f"  {colors.icon('shield')} {colors.bold('Security Vulnerability Scan')}")
        print(f"  {colors.icon('dash') * 40}")

        if scan_result.is_clean:
            print()
            print(f"  {colors.icon('ok')} {colors.green('No known vulnerabilities found!')}")
            print(f"  Scanned {scan_result.scanned_count} packages.")
            print()
            return

        # Summary
        print()
        print(f"  {colors.icon('fail')} {colors.red(f'Found {scan_result.total} vulnerabilities in {scan_result.affected_count} packages')}")
        print()

        # Severity breakdown
        if scan_result.critical_count > 0:
            colors.print_summary(
                "Critical", str(scan_result.critical_count), colors.red
            )
        if scan_result.high_count > 0:
            colors.print_summary(
                "High", str(scan_result.high_count), colors.yellow
            )
        if scan_result.medium_count > 0:
            colors.print_summary(
                "Medium", str(scan_result.medium_count), colors.blue
            )
        if scan_result.low_count > 0:
            colors.print_summary(
                "Low", str(scan_result.low_count), colors.dim
            )

        print()

        # Vulnerability table
        headers = ["Severity", "Package", "Version", "ID", "Title"]
        rows = []
        for v in sorted(
            scan_result.vulnerabilities,
            key=lambda x: SEVERITY_ORDER.index(x.severity),
        ):
            sev_display = v.severity
            rows.append([
                sev_display,
                v.package_name,
                v.package_version,
                v.id,
                v.title[:40],
            ])

        colors.print_table(headers, rows)
        print()
