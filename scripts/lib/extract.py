from __future__ import annotations

from .normalize import split_sentences
from .schemas import ComplaintUnit, ThreadRecord

PAIN_WORDS = {
    'hate', 'frustrating', 'annoying', 'pain', 'broken', 'manual', 'slow', 'waste', 'mess'
}
WORKAROUND_WORDS = {
    'spreadsheet', 'excel', 'google sheets', 'copy', 'paste', 'manually', 'workaround'
}
MONEY_WORDS = {
    'pay', 'price', 'cost', 'subscription', 'budget', 'expensive', 'cheap'
}
CONSEQUENCE_WORDS = {
    'missed', 'lost', 'error', 'deadline', 'churn', 'rework'
}


def _tags_for(text: str) -> set[str]:
    low = text.lower()
    tags: set[str] = set()
    if any(w in low for w in PAIN_WORDS):
        tags.add('pain')
    if any(w in low for w in WORKAROUND_WORDS):
        tags.add('workaround')
    if any(w in low for w in MONEY_WORDS):
        tags.add('money_talk')
    if any(w in low for w in CONSEQUENCE_WORDS):
        tags.add('consequence')
    if 'integrat' in low or 'sync' in low:
        tags.add('integration')
    return tags


def extract_units(threads: list[ThreadRecord]) -> list[ComplaintUnit]:
    units: list[ComplaintUnit] = []
    for t in threads:
        chunks = [('title', t.title), ('body', t.body)]
        chunks.extend(('comment', c.get('body', '')) for c in t.comments)
        for source, text in chunks:
            for sent in split_sentences(text):
                tags = _tags_for(sent)
                if not tags:
                    continue
                units.append(
                    ComplaintUnit(
                        text=sent,
                        subreddit=t.subreddit,
                        thread_id=t.thread_id,
                        author=t.author if source != 'comment' else 'commenter',
                        source=source,
                        tags=tags,
                        score=t.score,
                        permalink=t.permalink,
                    )
                )
    return units
