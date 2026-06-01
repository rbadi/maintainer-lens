from pathlib import Path
from unittest import TestCase

from maintainer_lens.models import Evidence, RepositorySnapshot, utc_now
from maintainer_lens.render import render_json, render_markdown
from maintainer_lens.scoring import build_report


class RenderTests(TestCase):
    def test_markdown_contains_scores_findings_and_evidence(self):
        snapshot = RepositorySnapshot(
            project_name="demo",
            root=Path("/tmp/demo"),
            generated_at=utc_now(),
            evidence=[
                Evidence("readme", "Readme", "present", "Found README.md.", path="README.md"),
                Evidence("license", "License", "missing", "No license found."),
            ],
        )
        report = build_report(snapshot)

        markdown = render_markdown(report)

        self.assertIn("# Maintainer Lens report for demo", markdown)
        self.assertIn("## Scores", markdown)
        self.assertIn("## Priority findings", markdown)
        self.assertIn("License: missing", markdown)

    def test_json_is_serialized(self):
        snapshot = RepositorySnapshot(
            project_name="demo",
            root=Path("."),
            generated_at=utc_now(),
            evidence=[Evidence("readme", "Readme", "present", "Found README.md.")],
        )
        report = build_report(snapshot)

        payload = render_json(report)

        self.assertIn('"project_name": "demo"', payload)
        self.assertIn('"overall_score"', payload)
