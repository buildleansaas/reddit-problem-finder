from __future__ import annotations

from statistics import mean

from .cluster import cluster_id
from .schemas import ClusterResult, ComplaintUnit


def _clamp(v: float) -> float:
    return max(0.0, min(100.0, round(v, 2)))


def score_cluster(label: str, units: list[ComplaintUnit]) -> ClusterResult:
    unique_authors = len({u.author for u in units})
    unique_threads = len({u.thread_id for u in units})
    unique_subreddits = len({u.subreddit for u in units})

    pain_hits = sum(1 for u in units if 'pain' in u.tags)
    consequence_hits = sum(1 for u in units if 'consequence' in u.tags)
    workaround_hits = sum(1 for u in units if 'workaround' in u.tags)
    money_hits = sum(1 for u in units if 'money_talk' in u.tags)
    integration_hits = sum(1 for u in units if 'integration' in u.tags)

    avg_score = mean([u.score for u in units]) if units else 0

    pain_intensity = _clamp(40 + pain_hits * 4 + consequence_hits * 5 + workaround_hits * 2 + min(avg_score / 5, 15))
    recurrence = _clamp(20 + unique_authors * 10 + unique_threads * 8 + unique_subreddits * 12)
    monetization = _clamp(25 + money_hits * 12 + min(workaround_hits * 3, 15))
    feasibility = _clamp(70 - integration_hits * 6 + min(workaround_hits * 2, 10))

    opportunity = _clamp(0.30 * pain_intensity + 0.30 * recurrence + 0.25 * monetization + 0.15 * feasibility)

    workarounds: list[str] = []
    for u in units:
        low = u.text.lower()
        if 'spreadsheet' in low or 'excel' in low:
            workarounds.append('Spreadsheet tracking')
        if 'copy' in low and 'paste' in low:
            workarounds.append('Copy/paste between tools')
        if 'manual' in low:
            workarounds.append('Manual process steps')
    workarounds = sorted(set(workarounds))

    evidence = []
    for u in units[:5]:
        evidence.append(
            {
                'subreddit': u.subreddit,
                'thread_id': u.thread_id,
                'permalink': u.permalink,
                'excerpt_redacted': u.text,
            }
        )

    return ClusterResult(
        cluster_id=cluster_id(label),
        canonical_problem=label,
        units=units,
        scores={
            'pain_intensity': pain_intensity,
            'recurrence': recurrence,
            'monetization': monetization,
            'feasibility': feasibility,
            'opportunity_score': opportunity,
            'confidence_score': _clamp(30 + unique_threads * 12 + unique_authors * 5),
        },
        signals={
            'unique_authors': unique_authors,
            'unique_threads': unique_threads,
            'unique_subreddits': unique_subreddits,
            'money_talk_mentions': money_hits,
            'workaround_mentions': workaround_hits,
        },
        current_workarounds=workarounds,
        evidence=evidence,
    )


def score_clusters(grouped: dict[str, list[ComplaintUnit]]) -> list[ClusterResult]:
    results = [score_cluster(label, units) for label, units in grouped.items()]
    return sorted(results, key=lambda x: x.scores['opportunity_score'], reverse=True)
