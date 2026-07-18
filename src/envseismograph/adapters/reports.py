from __future__ import annotations

from importlib.resources import files
from pathlib import Path

from jinja2 import Environment, select_autoescape

from envseismograph.domain.models import ComparisonReport, Severity


def render_html_report(report: ComparisonReport) -> str:
    template_source = (
        files("envseismograph")
        .joinpath("templates")
        .joinpath("report.html.j2")
        .read_text(encoding="utf-8")
    )
    env = Environment(autoescape=select_autoescape(["html", "xml"]))
    template = env.from_string(template_source)
    return template.render(report=report, severities=list(Severity))


def write_html_report(report: ComparisonReport, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_html_report(report), encoding="utf-8")

