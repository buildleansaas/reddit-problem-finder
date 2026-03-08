---
name: reddit-problem-finder
description: Analyze Reddit JSON fixtures or approved read-only API inputs to extract recurring complaints, cluster them, score SaaS opportunities, and produce evidence-backed Markdown and JSON briefs.
---

# reddit-problem-finder

Use this skill when a user wants to mine Reddit complaints for recurring pains, validate a market hypothesis from subreddit data, or turn Reddit fixtures into ranked product opportunity briefs.

## Workflow

1. Prefer fixture/import mode first.
2. Use `python3 scripts/reddit_problem_finder.py analyze --input ...`.
3. Review the generated `report.md` and `opportunities.json` in `runs/`.
4. Only discuss live Reddit collection if the user has approved API access and explicitly opts in.

## Safety defaults

- Read-only analysis only.
- No scraping or HTML collection.
- No posting, commenting, messaging, or outreach automation.
- Sensitive, NSFW, private, and quarantined communities are blocked by default.
- Usernames are redacted in output excerpts.

## Packaged references

- Policy notes: [references/reddit-policy-notes.md](/tmp/reddit-problem-finder/references/reddit-policy-notes.md)
- Scoring rubric: [references/scoring-rubric.md](/tmp/reddit-problem-finder/references/scoring-rubric.md)
- Output schema notes: [references/output-schemas.md](/tmp/reddit-problem-finder/references/output-schemas.md)

## Main entrypoints

- CLI: [scripts/reddit_problem_finder.py](/tmp/reddit-problem-finder/scripts/reddit_problem_finder.py)
- Tests: [tests/](/tmp/reddit-problem-finder/tests)
