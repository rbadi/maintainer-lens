"""Report renderers."""

from __future__ import annotations

import json
from dataclasses import asdict

from .models import MaintainerReport


def render_markdown(report: MaintainerReport) -> str:
    lines = [
        f"# Maintainer Lens report for {report.project_name}",
        "",
        f"Generated: {report.generated_at.isoformat()}",
        f"Repository path: `{report.root}`",
        "",
        f"Overall health: {report.overall_score}/100",
        "",
        "## Scores",
        "",
    ]
    for score in report.scores:
        lines.append(f"- {score.area}: {score.value}/100")
        lines.append(f"  - {score.summary}")
    lines.extend(["", "## Priority findings", ""])

    if report.findings:
        for finding in report.findings:
            lines.append(f"- {finding.severity.title()}: {finding.title}")
            lines.append(f"  - Area: {finding.area}")
            lines.append(f"  - Why: {finding.detail}")
            lines.append(f"  - Fix: {finding.recommendation}")
            lines.append(f"  - Evidence: {', '.join(finding.evidence_keys)}")
    else:
        lines.append("No priority findings. Keep monitoring the project as it grows.")

    lines.extend(["", "## Evidence", ""])
    for item in report.evidence:
        marker = "present" if item.status == "present" else item.status
        location = f" (`{item.path}`)" if item.path else ""
        lines.append(f"- {item.label}: {marker}{location}")
        lines.append(f"  - {item.detail}")
    return "\n".join(lines).rstrip() + "\n"


def render_json(report: MaintainerReport) -> str:
    return json.dumps(asdict(report), default=str, indent=2) + "\n"
