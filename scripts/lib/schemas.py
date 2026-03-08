from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ThreadRecord:
    thread_id: str
    subreddit: str
    title: str
    body: str
    author: str
    score: int = 0
    created_utc: str | None = None
    permalink: str | None = None
    comments: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class ComplaintUnit:
    text: str
    subreddit: str
    thread_id: str
    author: str
    source: str  # title|body|comment
    tags: set[str] = field(default_factory=set)
    score: int = 0
    permalink: str | None = None


@dataclass
class ClusterResult:
    cluster_id: str
    canonical_problem: str
    units: list[ComplaintUnit]
    scores: dict[str, float]
    signals: dict[str, int]
    current_workarounds: list[str]
    evidence: list[dict[str, Any]]


@dataclass
class RunResult:
    run_id: str
    query: str
    subreddits_analyzed: list[str]
    clusters: list[ClusterResult]
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        def cluster_to_dict(c: ClusterResult) -> dict[str, Any]:
            return {
                'cluster_id': c.cluster_id,
                'canonical_problem': c.canonical_problem,
                'scores': c.scores,
                'signals': c.signals,
                'current_workarounds': c.current_workarounds,
                'evidence': c.evidence,
            }

        return {
            'run_id': self.run_id,
            'query': self.query,
            'subreddits_analyzed': self.subreddits_analyzed,
            'warnings': self.warnings,
            'top_opportunities': [cluster_to_dict(c) for c in self.clusters],
        }
