from __future__ import annotations

import hashlib
import re
from collections import defaultdict

from .schemas import ComplaintUnit

CLUSTER_RULES: list[tuple[str, str]] = [
    (r'copy|paste|spreadsheet|excel|manual', 'Manual data juggling across tools'),
    (r'integrat|sync|api', 'Integration/sync reliability issues'),
    (r'price|cost|expensive|budget', 'Pricing and budget friction'),
    (r'support|response|ticket', 'Support response and resolution delays'),
]


def _cluster_label(text: str) -> str:
    low = text.lower()
    for pattern, label in CLUSTER_RULES:
        if re.search(pattern, low):
            return label
    tokens = re.findall(r'[a-z]{4,}', low)
    top = ' '.join(tokens[:3]) if tokens else 'general workflow friction'
    return f'Pain around {top}'


def cluster_units(units: list[ComplaintUnit], min_size: int = 2) -> dict[str, list[ComplaintUnit]]:
    grouped: dict[str, list[ComplaintUnit]] = defaultdict(list)
    for u in units:
        label = _cluster_label(u.text)
        grouped[label].append(u)
    return {k: v for k, v in grouped.items() if len(v) >= min_size}


def cluster_id(label: str) -> str:
    return 'pain_' + hashlib.md5(label.encode()).hexdigest()[:8]
