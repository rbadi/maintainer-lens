"""Transparent scoring rules for maintainer health reports."""

from __future__ import annotations

from .models import Evidence, Finding, MaintainerReport, RepositorySnapshot, Score

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


def build_report(snapshot: RepositorySnapshot) -> MaintainerReport:
    findings = build_findings(snapshot)
    scores = build_scores(snapshot)
    overall = round(sum(score.value for score in scores) / len(scores)) if scores else 0
    findings.sort(key=lambda item: (SEVERITY_ORDER[item.severity], item.area, item.title))
    return MaintainerReport(
        project_name=snapshot.project_name,
        root=str(snapshot.root),
        generated_at=snapshot.generated_at,
        overall_score=overall,
        scores=scores,
        findings=findings,
        evidence=snapshot.evidence,
    )


def build_scores(snapshot: RepositorySnapshot) -> list[Score]:
    return [
        Score("Onboarding", score_keys(snapshot, ["readme", "license", "contributing", "code_of_conduct", "docs"]), "How easily contributors can understand project norms."),
        Score("Security", score_keys(snapshot, ["security", "dependabot", "ci", "package_manifest"]), "Security reporting, dependency hygiene, and automated checks."),
        Score("Release hygiene", score_keys(snapshot, ["changelog", "ci", "tests", "package_manifest"]), "Signals that releases can be prepared repeatably."),
        Score("Automation", score_keys(snapshot, ["ci", "issue_templates", "pull_request_template", "dependabot"]), "Automation that reduces recurring maintainer work."),
        Score("Sustainability", score_keys(snapshot, ["maintainers", "contributing", "git_recent_commits", "git_contributors"]), "Ownership, activity, and handoff readiness."),
    ]


def score_keys(snapshot: RepositorySnapshot, keys: list[str]) -> int:
    values = [score_evidence(snapshot.get(key)) for key in keys]
    return round(sum(values) / len(values))


def score_evidence(evidence: Evidence) -> int:
    if evidence.status == "present":
        if isinstance(evidence.value, int) and evidence.value > 1:
            return 100
        return 90
    if evidence.status == "unknown":
        return 45
    return 20


def build_findings(snapshot: RepositorySnapshot) -> list[Finding]:
    findings: list[Finding] = []
    add_missing(
        findings,
        snapshot,
        "security",
        area="Security",
        severity="high",
        title="Add a SECURITY.md policy",
        detail="Users and contributors need a clear private path for reporting vulnerabilities.",
        recommendation="Add SECURITY.md with supported versions, disclosure instructions, and expected response timing.",
    )
    add_missing(
        findings,
        snapshot,
        "license",
        area="Onboarding",
        severity="high",
        title="Add an explicit open-source license",
        detail="Without a license, downstream users do not know whether they can legally use or modify the project.",
        recommendation="Add a LICENSE file and reference it from the README.",
    )
    add_missing(
        findings,
        snapshot,
        "contributing",
        area="Onboarding",
        severity="medium",
        title="Add a contributing guide",
        detail="New contributors need expectations for setup, tests, issue filing, and pull requests.",
        recommendation="Add CONTRIBUTING.md with local setup, test commands, and review expectations.",
    )
    add_missing(
        findings,
        snapshot,
        "maintainers",
        area="Sustainability",
        severity="medium",
        title="Document ownership and handoff paths",
        detail="Projects are easier to sustain when maintainers and ownership areas are explicit.",
        recommendation="Add CODEOWNERS, MAINTAINERS.md, or GOVERNANCE.md with ownership and escalation paths.",
    )
    add_missing(
        findings,
        snapshot,
        "changelog",
        area="Release hygiene",
        severity="medium",
        title="Document release history",
        detail="Users and maintainers need a durable place to understand changes between versions.",
        recommendation="Add CHANGELOG.md or RELEASES.md and update it during releases.",
    )
    add_missing(
        findings,
        snapshot,
        "ci",
        area="Automation",
        severity="high",
        title="Add continuous integration",
        detail="Maintainers need automated feedback before reviewing or merging changes.",
        recommendation="Add a CI workflow that runs tests and lightweight quality checks on pull requests.",
    )
    add_missing(
        findings,
        snapshot,
        "tests",
        area="Release hygiene",
        severity="high",
        title="Add tests or test discovery",
        detail="Release confidence is weak when Maintainer Lens cannot find a test suite.",
        recommendation="Add tests and document the command maintainers should run before release.",
    )
    add_missing(
        findings,
        snapshot,
        "issue_templates",
        area="Automation",
        severity="low",
        title="Add issue templates",
        detail="Templates reduce maintainer follow-up by collecting reproduction details up front.",
        recommendation="Add issue templates for bugs, feature requests, and support questions.",
    )
    add_missing(
        findings,
        snapshot,
        "pull_request_template",
        area="Automation",
        severity="low",
        title="Add a pull request template",
        detail="A PR template helps contributors include tests, screenshots, and release notes.",
        recommendation="Add .github/PULL_REQUEST_TEMPLATE.md with a short review checklist.",
    )

    if snapshot.get("git_recent_commits").status == "missing":
        findings.append(
            Finding(
                area="Sustainability",
                severity="medium",
                title="Recent git activity looks quiet",
                detail="No commits were detected in the last 90 days.",
                recommendation="If the project is active, push recent maintenance work or document the maintenance cadence.",
                evidence_keys=("git_recent_commits",),
            )
        )
    if snapshot.get("git_contributors").status == "present" and snapshot.get("git_contributors").value == 1:
        findings.append(
            Finding(
                area="Sustainability",
                severity="low",
                title="Single recent contributor detected",
                detail="Recent history appears to come from one author, which can create maintainer bus-factor risk.",
                recommendation="Document maintainer handoff expectations and consider inviting backup maintainers as the project grows.",
                evidence_keys=("git_contributors",),
            )
        )
    return findings


def add_missing(
    findings: list[Finding],
    snapshot: RepositorySnapshot,
    key: str,
    *,
    area: str,
    severity: str,
    title: str,
    detail: str,
    recommendation: str,
) -> None:
    if snapshot.get(key).status == "missing":
        findings.append(
            Finding(
                area=area,
                severity=severity,  # type: ignore[arg-type]
                title=title,
                detail=detail,
                recommendation=recommendation,
                evidence_keys=(key,),
            )
        )
