from __future__ import annotations

import json
from pathlib import Path

from .schemas import RunResult


def write_outputs(out_dir: Path, result: RunResult) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    md_path = out_dir / 'report.md'
    json_path = out_dir / 'opportunities.json'

    lines = [
        f"# Reddit Problem Finder Report ({result.run_id})",
        '',
        f"Query: **{result.query or 'n/a'}**",
        f"Subreddits analyzed: {', '.join(sorted(set(result.subreddits_analyzed))) or 'none'}",
        '',
    ]

    if result.warnings:
        lines += ['## Warnings'] + [f'- {w}' for w in result.warnings] + ['']

    lines += ['## Top opportunities', '']
    for idx, c in enumerate(result.clusters, start=1):
        lines += [
            f"### {idx}. {c.canonical_problem}",
            f"- opportunity score: {c.scores['opportunity_score']}",
            f"- recurrence: {c.scores['recurrence']} (threads={c.signals['unique_threads']}, authors={c.signals['unique_authors']})",
            f"- monetization: {c.scores['monetization']}",
            f"- workarounds: {', '.join(c.current_workarounds) or 'none noted'}",
            '',
        ]

    md_path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    json_path.write_text(json.dumps(result.to_dict(), indent=2) + '\n', encoding='utf-8')
    return md_path, json_path
