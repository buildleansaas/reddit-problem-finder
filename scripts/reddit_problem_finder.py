#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from lib.cluster import cluster_units
from lib.collectors import collect_live_stub, load_fixture
from lib.extract import extract_units
from lib.report import write_outputs
from lib.schemas import RunResult
from lib.score import score_clusters


def _default_run_id() -> str:
    return datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')


def cmd_analyze(args: argparse.Namespace) -> int:
    warnings: list[str] = []

    threads = []
    if args.input:
        threads, w = load_fixture(args.input, allow_sensitive=args.allow_sensitive)
        warnings.extend(w)

    if args.use_live_api:
        live_threads, w = collect_live_stub(True)
        warnings.extend(w)
        threads.extend(live_threads)

    if not args.input and not args.use_live_api:
        warnings.append('no inputs supplied; pass --input <fixture.json>')

    units = extract_units(threads)
    grouped = cluster_units(units, min_size=args.min_cluster_size)
    clusters = score_clusters(grouped)

    result = RunResult(
        run_id=args.run_id,
        query=args.query or '',
        subreddits_analyzed=sorted({t.subreddit for t in threads}),
        clusters=clusters,
        warnings=warnings,
    )

    out_dir = Path('runs') / args.run_id
    md_path, json_path = write_outputs(out_dir, result)
    print(f'Wrote: {md_path}')
    print(f'Wrote: {json_path}')
    if warnings:
        print('Warnings:')
        for w in warnings:
            print(f'- {w}')
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description='reddit-problem-finder CLI')
    sub = p.add_subparsers(dest='cmd', required=True)

    a = sub.add_parser('analyze', help='analyze fixtures and output ranked opportunities')
    a.add_argument('--input', help='Path to Reddit fixture JSON')
    a.add_argument('--query', help='Optional market query string')
    a.add_argument('--run-id', default=_default_run_id())
    a.add_argument('--min-cluster-size', type=int, default=2)
    a.add_argument('--allow-sensitive', action='store_true', help='Allow sensitive subreddits (off by default)')
    a.add_argument('--use-live-api', action='store_true', help='Opt in to live API collector stub')
    a.set_defaults(func=cmd_analyze)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == '__main__':
    raise SystemExit(main())
