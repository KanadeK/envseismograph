from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from envseismograph.adapters.files import (
    SnapshotLoadError,
    json_report,
    save_baseline,
    write_json_report,
)
from envseismograph.adapters.reports import render_html_report, write_html_report
from envseismograph.domain.models import ComparisonReport, Severity
from envseismograph.services.analyzer import analyze_snapshot_paths


class OutputFormat(str, Enum):
    TABLE = "table"
    JSON = "json"
    HTML = "html"


app = typer.Typer(
    help="Compare environment snapshots and explain runtime drift risk.",
    no_args_is_help=True,
)
console = Console()
error_console = Console(stderr=True)


@app.callback()
def main() -> None:
    """EnvSeismograph command group."""


@app.command()
def compare(
    snapshot_paths: Annotated[
        list[Path],
        typer.Argument(help="Two to four YAML or JSON snapshot files."),
    ],
    output_format: Annotated[
        OutputFormat,
        typer.Option("--format", "-f", help="Output format."),
    ] = OutputFormat.TABLE,
    output: Annotated[
        Path | None,
        typer.Option("--output", "-o", help="Write report to this file instead of stdout."),
    ] = None,
    gate: Annotated[
        Severity | None,
        typer.Option("--gate", help="Fail when this severity or higher is found."),
    ] = None,
    save_baseline_path: Annotated[
        Path | None,
        typer.Option(
            "--save-baseline",
            help="Save the first normalized snapshot as a baseline JSON file.",
        ),
    ] = None,
) -> None:
    """Compare two to four snapshots."""
    try:
        report = analyze_snapshot_paths(snapshot_paths, gate=gate)
    except (SnapshotLoadError, ValueError) as exc:
        error_console.print(f"[bold red]error:[/] {exc}")
        raise typer.Exit(1) from exc

    if save_baseline_path is not None:
        save_baseline(report.snapshots[0], save_baseline_path)

    _emit_report(report, output_format, output)
    if report.summary.gate_failed:
        raise typer.Exit(2)


@app.command()
def version() -> None:
    """Print the package version."""
    from envseismograph import __version__

    console.print(__version__)


def _emit_report(
    report: ComparisonReport,
    output_format: OutputFormat,
    output: Path | None,
) -> None:
    if output_format == OutputFormat.JSON:
        if output:
            write_json_report(report, output)
        else:
            console.print_json(json_report(report))
        return
    if output_format == OutputFormat.HTML:
        if output:
            write_html_report(report, output)
        else:
            console.print(render_html_report(report))
        return
    table = _report_table(report)
    if output:
        with output.open("w", encoding="utf-8") as handle:
            plain = Console(file=handle, color_system=None, width=120)
            plain.print(table)
    else:
        console.print(table)


def _report_table(report: ComparisonReport) -> Table:
    table = Table(title=f"EnvSeismograph: {report.summary.total_findings} drift findings")
    table.add_column("Severity", style="bold")
    table.add_column("Category")
    table.add_column("Subject")
    table.add_column("Explanation")
    for finding in report.findings:
        table.add_row(
            finding.severity.value,
            finding.category,
            finding.subject,
            finding.explanation,
        )
    return table


if __name__ == "__main__":
    app()
