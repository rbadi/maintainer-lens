"""Local repository scanner."""

from __future__ import annotations

import subprocess
from pathlib import Path

from .models import Evidence, RepositorySnapshot, utc_now

ROOT_FILES = {
    "readme": ("README.md", "README.rst", "README.txt"),
    "license": ("LICENSE", "LICENSE.md", "COPYING"),
    "contributing": ("CONTRIBUTING.md", "CONTRIBUTING.rst", ".github/CONTRIBUTING.md"),
    "security": ("SECURITY.md", ".github/SECURITY.md", "docs/SECURITY.md"),
    "code_of_conduct": ("CODE_OF_CONDUCT.md", ".github/CODE_OF_CONDUCT.md"),
    "changelog": ("CHANGELOG.md", "RELEASES.md", "HISTORY.md", "docs/CHANGELOG.md"),
    "maintainers": ("MAINTAINERS.md", "GOVERNANCE.md", "CODEOWNERS", ".github/CODEOWNERS", "docs/GOVERNANCE.md"),
    "dependabot": (".github/dependabot.yml", ".github/dependabot.yaml", "renovate.json", ".renovaterc"),
}

PACKAGE_FILES = (
    "pyproject.toml",
    "package.json",
    "Cargo.toml",
    "go.mod",
    "pom.xml",
    "build.gradle",
    "Gemfile",
)


def scan_repository(path: str | Path, project_name: str | None = None) -> RepositorySnapshot:
    root = Path(path).resolve()
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"repository path does not exist: {root}")

    snapshot = RepositorySnapshot(
        project_name=project_name or root.name,
        root=root,
        generated_at=utc_now(),
    )
    snapshot.evidence.extend(scan_named_files(root))
    snapshot.evidence.extend(scan_directories(root))
    snapshot.evidence.extend(scan_templates(root))
    snapshot.evidence.extend(scan_package_files(root))
    snapshot.evidence.extend(scan_git_activity(root))
    return snapshot


def scan_named_files(root: Path) -> list[Evidence]:
    evidence: list[Evidence] = []
    for key, candidates in ROOT_FILES.items():
        found = first_existing(root, candidates)
        label = readable_key(key)
        if found:
            evidence.append(
                Evidence(
                    key=key,
                    label=label,
                    status="present",
                    detail=f"Found {relative(root, found)}.",
                    path=relative(root, found),
                    value=file_size(found),
                )
            )
        else:
            evidence.append(Evidence(key=key, label=label, status="missing", detail="No matching file found."))
    return evidence


def scan_directories(root: Path) -> list[Evidence]:
    tests = count_paths(root, ["tests", "test"], ["test_*.py", "*_test.py", "*.test.js", "*.spec.ts"])
    docs = count_paths(root, ["docs", "doc"], ["*.md", "*.rst"])
    workflows = count_paths(root / ".github" / "workflows", [], ["*.yml", "*.yaml"]) if (root / ".github").exists() else 0

    return [
        count_evidence("tests", "Tests", tests, "test files or test directories"),
        count_evidence("docs", "Documentation directory", docs, "docs files or docs directories"),
        count_evidence("ci", "CI workflows", workflows, "GitHub Actions workflows"),
    ]


def scan_templates(root: Path) -> list[Evidence]:
    issue_count = count_paths(root / ".github" / "ISSUE_TEMPLATE", [], ["*.md", "*.yml", "*.yaml"])
    issue_single = 1 if (root / ".github" / "ISSUE_TEMPLATE.md").exists() else 0
    pr_count = 1 if (root / ".github" / "PULL_REQUEST_TEMPLATE.md").exists() else 0
    pr_count += count_paths(root / ".github" / "PULL_REQUEST_TEMPLATE", [], ["*.md"])
    return [
        count_evidence("issue_templates", "Issue templates", issue_count + issue_single, "issue templates"),
        count_evidence("pull_request_template", "Pull request template", pr_count, "pull request templates"),
    ]


def scan_package_files(root: Path) -> list[Evidence]:
    found = [name for name in PACKAGE_FILES if (root / name).exists()]
    if found:
        return [
            Evidence(
                key="package_manifest",
                label="Package manifest",
                status="present",
                detail=f"Found {', '.join(found)}.",
                path=found[0],
                value=len(found),
            )
        ]
    return [Evidence(key="package_manifest", label="Package manifest", status="missing", detail="No common package manifest found.")]


def scan_git_activity(root: Path) -> list[Evidence]:
    if not (root / ".git").exists():
        return [
            Evidence(key="git_recent_commits", label="Recent commits", status="unknown", detail="No .git directory found."),
            Evidence(key="git_contributors", label="Recent contributors", status="unknown", detail="No .git directory found."),
        ]

    commit_count = git_count(root, ["rev-list", "--count", "--since=90 days ago", "HEAD"])
    contributors = git_authors(root, limit=100)
    return [
        count_evidence("git_recent_commits", "Recent commits", commit_count, "commits in the last 90 days"),
        count_evidence("git_contributors", "Recent contributors", len(contributors), "unique authors in recent history"),
    ]


def first_existing(root: Path, candidates: tuple[str, ...]) -> Path | None:
    for candidate in candidates:
        path = root / candidate
        if path.exists():
            return path
    return None


def count_paths(root: Path, directories: list[str], patterns: list[str]) -> int:
    total = 0
    for directory in directories:
        if (root / directory).exists():
            total += 1
    if root.exists():
        for pattern in patterns:
            total += sum(1 for path in root.rglob(pattern) if ".git" not in path.parts)
    return total


def count_evidence(key: str, label: str, count: int, noun: str) -> Evidence:
    if count > 0:
        return Evidence(key=key, label=label, status="present", detail=f"Found {count} {noun}.", value=count)
    return Evidence(key=key, label=label, status="missing", detail=f"Found no {noun}.", value=0)


def git_count(root: Path, args: list[str]) -> int:
    try:
        result = subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True, timeout=10)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError):
        return 0
    try:
        return int(result.stdout.strip() or "0")
    except ValueError:
        return 0


def git_authors(root: Path, limit: int) -> set[str]:
    try:
        result = subprocess.run(
            ["git", "log", f"-n{limit}", "--format=%ae"],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError):
        return set()
    return {line.strip().lower() for line in result.stdout.splitlines() if line.strip()}


def readable_key(key: str) -> str:
    return key.replace("_", " ").title()


def relative(root: Path, path: Path) -> str:
    return str(path.relative_to(root)).replace("\\", "/")


def file_size(path: Path) -> int:
    try:
        return path.stat().st_size
    except OSError:
        return 0
