from pathlib import Path
from unittest import TestCase

from maintainer_lens.models import Evidence, RepositorySnapshot, utc_now
from maintainer_lens.scoring import build_report


class ScoringTests(TestCase):
    def test_missing_security_creates_high_finding(self):
        snapshot = RepositorySnapshot(
            project_name="demo",
            root=Path("."),
            generated_at=utc_now(),
            evidence=[
                Evidence("security", "Security", "missing", "No SECURITY.md found."),
                Evidence("license", "License", "present", "Found LICENSE."),
                Evidence("contributing", "Contributing", "present", "Found CONTRIBUTING.md."),
                Evidence("code_of_conduct", "Code Of Conduct", "present", "Found CODE_OF_CONDUCT.md."),
                Evidence("docs", "Docs", "present", "Found docs."),
                Evidence("dependabot", "Dependabot", "missing", "No dependency update config."),
                Evidence("ci", "CI", "present", "Found workflow."),
                Evidence("package_manifest", "Package Manifest", "present", "Found pyproject.toml."),
                Evidence("changelog", "Changelog", "present", "Found CHANGELOG.md."),
                Evidence("tests", "Tests", "present", "Found tests."),
                Evidence("issue_templates", "Issue Templates", "missing", "No issue templates."),
                Evidence("pull_request_template", "Pull Request Template", "missing", "No PR template."),
                Evidence("maintainers", "Maintainers", "missing", "No ownership file."),
                Evidence("git_recent_commits", "Recent Commits", "unknown", "No git."),
                Evidence("git_contributors", "Recent Contributors", "unknown", "No git."),
            ],
        )

        report = build_report(snapshot)

        titles = {finding.title for finding in report.findings}
        self.assertIn("Add a SECURITY.md policy", titles)
        self.assertTrue(any(finding.severity == "high" for finding in report.findings))
        self.assertGreater(report.overall_score, 0)

    def test_complete_snapshot_has_no_required_high_findings(self):
        evidence = [
            Evidence(key, key, "present", "present", value=1)
            for key in [
                "readme",
                "license",
                "contributing",
                "code_of_conduct",
                "docs",
                "security",
                "dependabot",
                "ci",
                "package_manifest",
                "changelog",
                "tests",
                "issue_templates",
                "pull_request_template",
                "maintainers",
            ]
        ]
        evidence.extend(
            [
                Evidence("git_recent_commits", "Recent Commits", "present", "Found commits.", value=5),
                Evidence("git_contributors", "Recent Contributors", "present", "Found contributors.", value=2),
            ]
        )
        snapshot = RepositorySnapshot("complete", Path("."), utc_now(), evidence=evidence)

        report = build_report(snapshot)

        self.assertGreaterEqual(report.overall_score, 90)
        self.assertFalse([finding for finding in report.findings if finding.severity == "high"])
