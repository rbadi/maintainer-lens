"""Data models for Maintainer Lens."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

EvidenceStatus = Literal["present", "missing", "unknown"]
Severity = Literal["critical", "high", "medium", "low"]


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class Evidence:
    key: str
    label: str
    status: EvidenceStatus
    detail: str
    path: str | None = None
    value: int | str | None = None

    @property
    def present(self) -> bool:
        return self.status == "present"


@dataclass(frozen=True)
class Finding:
    area: str
    severity: Severity
    title: str
    detail: str
    recommendation: str
    evidence_keys: tuple[str, ...]


@dataclass(frozen=True)
class Score:
    area: str
    value: int
    summary: str


@dataclass
class RepositorySnapshot:
    project_name: str
    root: Path
    generated_at: datetime
    evidence: list[Evidence] = field(default_factory=list)

    def get(self, key: str) -> Evidence:
        for item in self.evidence:
            if item.key == key:
                return item
        return Evidence(key=key, label=key, status="unknown", detail="Evidence was not collected.")


@dataclass
class MaintainerReport:
    project_name: str
    root: str
    generated_at: datetime
    overall_score: int
    scores: list[Score]
    findings: list[Finding]
    evidence: list[Evidence]
