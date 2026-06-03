"""LockLens CLI entry point.

Provides the command-line interface for LockLens using argparse.
Supports commands: scan, analyze, outdated, audit, tree, licenses, diff, report, list.
"""

import argparse
import os
import sys
from typing import List, Optional

from locklens import __version__
from locklens.core.analyzer import DependencyAnalyzer
from locklens.core.differ import LockFileDiffer
from locklens.core.parser import ParserEngine
from locklens.core.reporter import ReportGenerator
from locklens.core.scanner import SecurityScanner
from locklens.core.visualizer import TreeVisualizer
from locklens.utils import colors


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser for the LockLens CLI.

    Returns:
        Configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        prog="locklens",
        description="LockLens - Lightweight terminal dependency lock file analysis engine",
        epilog="Examples:\n"
               "  locklens scan ./my-project\n"
               "  locklens analyze package-lock.json\n"
               "  locklens outdated requirements.txt\n"
               "  locklens audit package-lock.json\n"
               "  locklens tree Cargo.lock\n"
               "  locklens licenses Gemfile.lock\n"
               "  locklens diff package-lock-v1.json package-lock-v2.json\n"
               "  locklens report yarn.lock -f html -o report.html\n",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "-V", "--version",
        action="version",
        version=f"LockLens v{__version__}",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        help="Available commands",
    )

    # scan command
    scan_parser = subparsers.add_parser(
        "scan",
        help="Scan a project directory for lock files",
    )
    scan_parser.add_argument(
        "path",
        help="Path to the project directory",
    )
    scan_parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output",
    )

    # analyze command
    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Analyze a specific lock file",
    )
    analyze_parser.add_argument(
        "lockfile",
        help="Path to the lock file",
    )
    analyze_parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON",
    )

    # outdated command
    outdated_parser = subparsers.add_parser(
        "outdated",
        help="Check for outdated dependencies",
    )
    outdated_parser.add_argument(
        "lockfile",
        help="Path to the lock file",
    )
    outdated_parser.add_argument(
        "--no-remote",
        action="store_true",
        help="Skip remote registry checks (offline mode)",
    )

    # audit command
    audit_parser = subparsers.add_parser(
        "audit",
        help="Security vulnerability scan",
    )
    audit_parser.add_argument(
        "lockfile",
        help="Path to the lock file",
    )
    audit_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show verbose output during scanning",
    )

    # tree command
    tree_parser = subparsers.add_parser(
        "tree",
        help="Show dependency tree",
    )
    tree_parser.add_argument(
        "lockfile",
        help="Path to the lock file",
    )
    tree_parser.add_argument(
        "--depth", "-d",
        type=int,
        default=5,
        help="Maximum tree depth (default: 5)",
    )
    tree_parser.add_argument(
        "--no-versions",
        action="store_true",
        help="Hide version numbers",
    )
    tree_parser.add_argument(
        "--flat",
        action="store_true",
        help="Show flat list instead of tree",
    )

    # licenses command
    licenses_parser = subparsers.add_parser(
        "licenses",
        help="Check license compliance",
    )
    licenses_parser.add_argument(
        "lockfile",
        help="Path to the lock file",
    )

    # diff command
    diff_parser = subparsers.add_parser(
        "diff",
        help="Compare two lock files",
    )
    diff_parser.add_argument(
        "file1",
        help="Path to the first lock file",
    )
    diff_parser.add_argument(
        "file2",
        help="Path to the second lock file",
    )

    # report command
    report_parser = subparsers.add_parser(
        "report",
        help="Generate a report in specified format",
    )
    report_parser.add_argument(
        "lockfile",
        help="Path to the lock file",
    )
    report_parser.add_argument(
        "-f", "--format",
        choices=["json", "md", "html", "csv"],
        default="json",
        help="Report format (default: json)",
    )
    report_parser.add_argument(
        "-o", "--output",
        help="Output file path (default: stdout)",
    )

    # list command
    list_parser = subparsers.add_parser(
        "list",
        help="List supported lock file formats",
    )

    return parser


def cmd_scan(args: argparse.Namespace) -> int:
    """Execute the scan command.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    path = args.path

    if not os.path.isdir(path):
        print(f"  {colors.icon('fail')} {colors.red(f'Directory not found: {path}')}")
        return 1

    print()
    print(f"  {colors.icon('scan')} {colors.bold(f'Scanning directory: {os.path.abspath(path)}')}")
    print(f"  {colors.icon('dash') * 50}")

    try:
        results = ParserEngine.scan_directory(path)
    except Exception as e:
        print(f"  {colors.icon('fail')} {colors.red(f'Error scanning directory: {e}')}")
        return 1

    if not results:
        print(f"  {colors.icon('warn')} {colors.yellow('No lock files found in directory.')}")
        return 0

    print()
    for result in results:
        basename = os.path.basename(result.lock_file_path)
        if result.has_errors:
            print(
                f"  {colors.icon('fail')} {colors.red(basename)}"
                f" - {len(result.errors)} error(s)"
            )
            for error in result.errors:
                print(f"    {colors.dim(f'  Error: {error}')}")
        else:
            print(
                f"  {colors.icon('ok')} {colors.green(basename)}"
                f" - {result.total_count} dependencies"
                f" ({result.lock_file_type})"
            )

    print()
    print(f"  {colors.icon('star')} Found {colors.bold(str(len(results)))} lock file(s)")
    print()
    return 0


def cmd_analyze(args: argparse.Namespace) -> int:
    """Execute the analyze command.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code.
    """
    try:
        result = ParserEngine.parse(args.lockfile)
    except (FileNotFoundError, ValueError) as e:
        print(f"  {colors.icon('fail')} {colors.red(str(e))}")
        return 1

    if result.has_errors:
        for error in result.errors:
            print(f"  {colors.icon('warn')} {colors.yellow(f'Warning: {error}')}")

    if args.json:
        import json
        print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
        return 0

    analyzer = DependencyAnalyzer(result)
    analyzer.print_summary()
    return 0


def cmd_outdated(args: argparse.Namespace) -> int:
    """Execute the outdated command.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code.
    """
    try:
        result = ParserEngine.parse(args.lockfile)
    except (FileNotFoundError, ValueError) as e:
        print(f"  {colors.icon('fail')} {colors.red(str(e))}")
        return 1

    print()
    print(f"  {colors.icon('scan')} {colors.bold('Checking for outdated dependencies...')}")
    print(f"  {colors.icon('dash') * 50}")

    analyzer = DependencyAnalyzer(result)
    check_remote = not args.no_remote

    if not check_remote:
        print(f"  {colors.icon('warn')} {colors.yellow('Offline mode - skipping remote checks')}")

    outdated = analyzer.find_outdated(check_remote=check_remote)

    if not outdated:
        print()
        print(f"  {colors.icon('ok')} {colors.green('All dependencies are up to date!')}")
        print()
        return 0

    print()
    print(
        f"  {colors.icon('warn')} "
        f"{colors.yellow(f'Found {len(outdated)} outdated dependencies')}"
    )
    print()

    headers = ["Package", "Current", "Latest", "Source"]
    rows = []
    for item in outdated:
        rows.append([
            item["name"],
            item["current_version"],
            colors.green(item["latest_version"]),
            item["source"],
        ])

    colors.print_table(headers, rows)
    print()
    return 0


def cmd_audit(args: argparse.Namespace) -> int:
    """Execute the audit command.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code.
    """
    try:
        result = ParserEngine.parse(args.lockfile)
    except (FileNotFoundError, ValueError) as e:
        print(f"  {colors.icon('fail')} {colors.red(str(e))}")
        return 1

    scanner = SecurityScanner(result)
    scan_result = scanner.scan(verbose=args.verbose)
    scanner.print_report(scan_result)

    return 1 if not scan_result.is_clean else 0


def cmd_tree(args: argparse.Namespace) -> int:
    """Execute the tree command.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code.
    """
    try:
        result = ParserEngine.parse(args.lockfile)
    except (FileNotFoundError, ValueError) as e:
        print(f"  {colors.icon('fail')} {colors.red(str(e))}")
        return 1

    visualizer = TreeVisualizer(result)

    if args.flat:
        visualizer.print_flat()
    else:
        visualizer.print_tree(
            max_depth=args.depth,
            show_versions=not args.no_versions,
        )

    return 0


def cmd_licenses(args: argparse.Namespace) -> int:
    """Execute the licenses command.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code.
    """
    try:
        result = ParserEngine.parse(args.lockfile)
    except (FileNotFoundError, ValueError) as e:
        print(f"  {colors.icon('fail')} {colors.red(str(e))}")
        return 1

    analyzer = DependencyAnalyzer(result)
    categories = analyzer.categorize_licenses()

    print()
    print(f"  {colors.icon('doc')} {colors.bold('License Compliance Report')}")
    print(f"  {colors.icon('dash') * 50}")
    print()

    # Permissive licenses
    if categories["permissive"]:
        print(f"  {colors.icon('ok')} {colors.green('Permissive Licenses')} ({len(categories['permissive'])})")
        for name in sorted(categories["permissive"]):
            print(f"    {colors.icon('bullet')} {name}")
        print()

    # Copyleft licenses
    if categories["copyleft"]:
        print(f"  {colors.icon('warn')} {colors.yellow('Copyleft Licenses')} ({len(categories['copyleft'])})")
        for name in sorted(categories["copyleft"]):
            print(f"    {colors.icon('bullet')} {name}")
        print()

    # Unknown licenses
    if categories["unknown"]:
        print(f"  {colors.icon('fail')} {colors.red('Unknown/No License')} ({len(categories['unknown'])})")
        for name in sorted(categories["unknown"]):
            print(f"    {colors.icon('bullet')} {name}")
        print()

    # Proprietary (none expected from lock files)
    if categories["proprietary"]:
        print(f"  {colors.icon('fail')} {colors.red('Proprietary')} ({len(categories['proprietary'])})")
        for name in sorted(categories["proprietary"]):
            print(f"    {colors.icon('bullet')} {name}")
        print()

    return 0


def cmd_diff(args: argparse.Namespace) -> int:
    """Execute the diff command.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code.
    """
    try:
        result1 = ParserEngine.parse(args.file1)
    except (FileNotFoundError, ValueError) as e:
        print(f"  {colors.icon('fail')} {colors.red(f'Error loading file 1: {e}')}")
        return 1

    try:
        result2 = ParserEngine.parse(args.file2)
    except (FileNotFoundError, ValueError) as e:
        print(f"  {colors.icon('fail')} {colors.red(f'Error loading file 2: {e}')}")
        return 1

    differ = LockFileDiffer(result1, result2)
    diff = differ.compare()
    differ.print_diff(diff)

    return 0


def cmd_report(args: argparse.Namespace) -> int:
    """Execute the report command.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code.
    """
    try:
        result = ParserEngine.parse(args.lockfile)
    except (FileNotFoundError, ValueError) as e:
        print(f"  {colors.icon('fail')} {colors.red(str(e))}")
        return 1

    reporter = ReportGenerator(result)

    try:
        report = reporter.generate(format=args.format, output_path=args.output)
        if not args.output:
            print(report)
    except ValueError as e:
        print(f"  {colors.icon('fail')} {colors.red(str(e))}")
        return 1

    return 0


def cmd_list(args: argparse.Namespace) -> int:
    """Execute the list command.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code.
    """
    formats = ParserEngine.supported_formats()

    print()
    print(f"  {colors.icon('lock')} {colors.bold('Supported Lock File Formats')}")
    print(f"  {colors.icon('dash') * 50}")
    print()

    headers = ["File Name", "Type"]
    rows = []
    for filename, file_type in sorted(formats.items()):
        rows.append([filename, file_type])

    colors.print_table(headers, rows)
    print()
    print(f"  Total: {len(formats)} formats supported")
    print()
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    """Main entry point for the LockLens CLI.

    Args:
        argv: Command-line arguments (defaults to sys.argv[1:]).

    Returns:
        Exit code (0 for success, non-zero for errors).
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help()
        return 0

    # Handle NO_COLOR environment variable
    if os.environ.get("NO_COLOR"):
        os.environ["FORCE_COLOR"] = "0"

    # Dispatch to command handler
    handlers = {
        "scan": cmd_scan,
        "analyze": cmd_analyze,
        "outdated": cmd_outdated,
        "audit": cmd_audit,
        "tree": cmd_tree,
        "licenses": cmd_licenses,
        "diff": cmd_diff,
        "report": cmd_report,
        "list": cmd_list,
    }

    handler = handlers.get(args.command)
    if handler:
        try:
            return handler(args)
        except KeyboardInterrupt:
            print()
            print(f"  {colors.icon('warn')} {colors.yellow('Interrupted by user')}")
            return 130
        except Exception as e:
            print(f"  {colors.icon('fail')} {colors.red(f'Unexpected error: {e}')}")
            return 1
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
