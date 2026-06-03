"""Report generation in multiple formats.

Generates reports from dependency analysis data in:
- JSON
- Markdown
- HTML
- CSV
"""

import csv
import io
import json
import os
from datetime import datetime
from typing import Dict, List, Optional

from locklens.parsers import Dependency, ParseResult
from locklens.utils import colors


class ReportGenerator:
    """Generates dependency analysis reports in multiple formats.

    Supported formats: json, md (markdown), html, csv.
    """

    def __init__(self, result: ParseResult):
        """Initialize report generator with parse results.

        Args:
            result: The ParseResult to generate reports from.
        """
        self.result = result

    def generate(self, format: str, output_path: Optional[str] = None) -> str:
        """Generate a report in the specified format.

        Args:
            format: Output format ('json', 'md', 'html', 'csv').
            output_path: Optional file path to write the report to.

        Returns:
            The generated report as a string.
        """
        format = format.lower().strip(".")

        generators = {
            "json": self._generate_json,
            "md": self._generate_markdown,
            "markdown": self._generate_markdown,
            "html": self._generate_html,
            "csv": self._generate_csv,
        }

        generator = generators.get(format)
        if not generator:
            supported = ", ".join(generators.keys())
            raise ValueError(f"Unsupported report format: {format}. Supported: {supported}")

        report = generator()

        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(report)
            print(f"  {colors.icon('ok')} Report saved to {colors.green(output_path)}")

        return report

    def _generate_json(self) -> str:
        """Generate a JSON report.

        Returns:
            JSON-formatted report string.
        """
        data = {
            "report_type": "LockLens Dependency Report",
            "generated_at": datetime.now().isoformat(),
            "lock_file": self.result.lock_file_path,
            "lock_file_type": self.result.lock_file_type,
            "metadata": self.result.metadata,
            "summary": {
                "total_dependencies": self.result.total_count,
                "direct_dependencies": self.result.direct_count,
                "dev_dependencies": self.result.dev_count,
                "errors": len(self.result.errors),
            },
            "dependencies": [d.to_dict() for d in self.result.dependencies],
        }

        if self.result.errors:
            data["errors"] = self.result.errors

        return json.dumps(data, indent=2, ensure_ascii=False)

    def _generate_markdown(self) -> str:
        """Generate a Markdown report.

        Returns:
            Markdown-formatted report string.
        """
        lines: List[str] = []

        lines.append("# LockLens Dependency Report")
        lines.append("")
        lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"**Lock File:** `{self.result.lock_file_path}`")
        lines.append(f"**Type:** {self.result.lock_file_type}")
        lines.append("")

        # Summary
        lines.append("## Summary")
        lines.append("")
        lines.append(f"| Metric | Value |")
        lines.append(f"|--------|-------|")
        lines.append(f"| Total Dependencies | {self.result.total_count} |")
        lines.append(f"| Direct Dependencies | {self.result.direct_count} |")
        lines.append(f"| Dev Dependencies | {self.result.dev_count} |")
        lines.append(f"| Errors | {len(self.result.errors)} |")
        lines.append("")

        # Metadata
        if self.result.metadata:
            lines.append("## Metadata")
            lines.append("")
            for key, value in self.result.metadata.items():
                lines.append(f"- **{key}:** {value}")
            lines.append("")

        # Dependencies table
        lines.append("## Dependencies")
        lines.append("")
        lines.append("| Name | Version | Source | License | Direct | Dev |")
        lines.append("|------|---------|--------|---------|--------|-----|")

        for dep in self.result.dependencies:
            direct = "Yes" if dep.is_direct else "No"
            dev = "Yes" if dep.is_dev else "No"
            license_str = dep.license or "-"
            lines.append(
                f"| {dep.name} | {dep.version or '-'} | "
                f"{dep.source or '-'} | {license_str} | "
                f"{direct} | {dev} |"
            )

        lines.append("")

        # Errors
        if self.result.errors:
            lines.append("## Errors")
            lines.append("")
            for error in self.result.errors:
                lines.append(f"- {error}")
            lines.append("")

        return "\n".join(lines)

    def _generate_html(self) -> str:
        """Generate an HTML report.

        Returns:
            HTML-formatted report string.
        """
        deps_rows = ""
        for dep in self.result.dependencies:
            direct = "Yes" if dep.is_direct else "No"
            dev = "Yes" if dep.is_dev else "No"
            license_str = dep.license or "-"
            deps_rows += f"""
            <tr>
                <td>{dep.name}</td>
                <td>{dep.version or '-'}</td>
                <td>{dep.source or '-'}</td>
                <td>{license_str}</td>
                <td>{direct}</td>
                <td>{dev}</td>
            </tr>"""

        errors_html = ""
        if self.result.errors:
            error_items = "".join(f"<li>{e}</li>" for e in self.result.errors)
            errors_html = f"""
            <div class="section">
                <h2>Errors</h2>
                <ul>{error_items}</ul>
            </div>"""

        metadata_rows = ""
        if self.result.metadata:
            for key, value in self.result.metadata.items():
                metadata_rows += f"<tr><td>{key}</td><td>{value}</td></tr>"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LockLens Dependency Report</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 20px;
        }}
        .header h1 {{ margin-bottom: 10px; }}
        .header .meta {{ opacity: 0.9; font-size: 14px; }}
        .section {{
            background: white;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .section h2 {{
            color: #333;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #eee;
        }}
        .summary-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
        }}
        .summary-card {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 8px;
            text-align: center;
        }}
        .summary-card .number {{
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }}
        .summary-card .label {{
            font-size: 0.9em;
            color: #666;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 14px;
        }}
        th {{
            background: #667eea;
            color: white;
            padding: 12px 10px;
            text-align: left;
        }}
        td {{
            padding: 10px;
            border-bottom: 1px solid #eee;
        }}
        tr:hover {{ background: #f8f9fa; }}
        .badge {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: bold;
        }}
        .badge-yes {{ background: #d4edda; color: #155724; }}
        .badge-no {{ background: #f8d7da; color: #721c24; }}
        .footer {{
            text-align: center;
            color: #999;
            font-size: 12px;
            margin-top: 20px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>LockLens Dependency Report</h1>
        <div class="meta">
            Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} |
            Lock File: {self.result.lock_file_path} |
            Type: {self.result.lock_file_type}
        </div>
    </div>

    <div class="section">
        <h2>Summary</h2>
        <div class="summary-grid">
            <div class="summary-card">
                <div class="number">{self.result.total_count}</div>
                <div class="label">Total Dependencies</div>
            </div>
            <div class="summary-card">
                <div class="number">{self.result.direct_count}</div>
                <div class="label">Direct Dependencies</div>
            </div>
            <div class="summary-card">
                <div class="number">{self.result.dev_count}</div>
                <div class="label">Dev Dependencies</div>
            </div>
            <div class="summary-card">
                <div class="number">{len(self.result.errors)}</div>
                <div class="label">Errors</div>
            </div>
        </div>
    </div>

    <div class="section">
        <h2>Dependencies</h2>
        <table>
            <thead>
                <tr>
                    <th>Name</th>
                    <th>Version</th>
                    <th>Source</th>
                    <th>License</th>
                    <th>Direct</th>
                    <th>Dev</th>
                </tr>
            </thead>
            <tbody>
                {deps_rows}
            </tbody>
        </table>
    </div>

    {errors_html}

    <div class="footer">
        Generated by <strong>LockLens</strong> v1.0.0
    </div>
</body>
</html>"""
        return html

    def _generate_csv(self) -> str:
        """Generate a CSV report.

        Returns:
            CSV-formatted report string.
        """
        output = io.StringIO()
        writer = csv.writer(output)

        # Header
        writer.writerow([
            "Name", "Version", "Source", "License",
            "Direct", "Dev", "Dependencies",
        ])

        # Data rows
        for dep in self.result.dependencies:
            writer.writerow([
                dep.name,
                dep.version or "",
                dep.source or "",
                dep.license or "",
                "Yes" if dep.is_direct else "No",
                "Yes" if dep.is_dev else "No",
                ", ".join(dep.dependencies),
            ])

        return output.getvalue()
