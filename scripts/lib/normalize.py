from __future__ import annotations

import re
from typing import Any

from .schemas import ThreadRecord

SENSITIVE_SUBREDDITS = {
    'depression',
    'suicidewatch',
    'addiction',
    'opiates',
    'mentalhealth',
    'sex',
    'sexuality',
    'politics',
    'conservative',
    'liberal',
    'teenagers',
}


def redact_username(text: str) -> str:
    text = re.sub(r"u/[A-Za-z0-9_-]+", "u/[redacted]", text)
    text = re.sub(r"@[A-Za-z0-9_-]+", "@[redacted]", text)
    return text


def clean_text(text: str | None) -> str:
    if not text:
        return ''
    out = text.replace('\r', ' ').replace('\n', ' ')
    out = re.sub(r"\s+", ' ', out).strip()
    return redact_username(out)


def split_sentences(text: str) -> list[str]:
    if not text:
        return []
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def flatten_comments(comments: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    if not comments:
        return []
    flat: list[dict[str, Any]] = []

    def walk(nodes: list[dict[str, Any]]) -> None:
        for c in nodes:
            if not isinstance(c, dict):
                continue
            body = clean_text(c.get('body') or c.get('text'))
            if body and body.lower() not in {'[deleted]', '[removed]'}:
                flat.append(
                    {
                        'body': body,
                        'author': c.get('author', 'unknown'),
                        'score': int(c.get('score', 0) or 0),
                    }
                )
            replies = c.get('replies')
            if isinstance(replies, list):
                walk(replies)

    walk(comments)
    return flat


def _parse_posts(subreddit: str, posts: list[dict[str, Any]]) -> list[ThreadRecord]:
    parsed: list[ThreadRecord] = []
    for p in posts:
        title = clean_text(p.get('title'))
        body = clean_text(p.get('selftext') or p.get('body') or p.get('text'))
        if not title and not body:
            continue
        parsed.append(
            ThreadRecord(
                thread_id=str(p.get('id') or p.get('thread_id') or ''),
                subreddit=subreddit,
                title=title,
                body=body,
                author=str(p.get('author', 'unknown')),
                score=int(p.get('score', 0) or 0),
                created_utc=str(p.get('created_utc') or '') or None,
                permalink=p.get('permalink') or p.get('url'),
                comments=flatten_comments(p.get('comments', [])),
            )
        )
    return parsed


def parse_fixture(payload: Any, allow_sensitive: bool = False) -> tuple[list[ThreadRecord], list[str]]:
    warnings: list[str] = []
    threads: list[ThreadRecord] = []

    if isinstance(payload, dict) and 'subreddits' in payload:
        for sr in payload.get('subreddits', []):
            name = str(sr.get('name') or sr.get('subreddit') or '').lower()
            if not name:
                continue
            if not allow_sensitive and name in SENSITIVE_SUBREDDITS:
                warnings.append(f'blocked sensitive subreddit: {name}')
                continue
            if sr.get('nsfw') or sr.get('private') or sr.get('quarantined'):
                warnings.append(f'blocked restricted subreddit: {name}')
                continue
            threads.extend(_parse_posts(name, sr.get('posts', [])))
        return threads, warnings

    if isinstance(payload, dict) and 'posts' in payload:
        name = str(payload.get('subreddit') or 'unknown').lower()
        if not allow_sensitive and name in SENSITIVE_SUBREDDITS:
            return [], [f'blocked sensitive subreddit: {name}']
        threads.extend(_parse_posts(name, payload.get('posts', [])))
        return threads, warnings

    if isinstance(payload, list):
        threads.extend(_parse_posts('unknown', payload))
        return threads, warnings

    return [], ['unsupported fixture format']
