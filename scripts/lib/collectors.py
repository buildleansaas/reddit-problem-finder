from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from .normalize import parse_fixture
from .schemas import ThreadRecord


def load_fixture(path: str, allow_sensitive: bool = False) -> tuple[list[ThreadRecord], list[str]]:
    payload: Any = json.loads(Path(path).read_text(encoding='utf-8'))
    return parse_fixture(payload, allow_sensitive=allow_sensitive)


def collect_live_stub(enabled_flag: bool) -> tuple[list[ThreadRecord], list[str]]:
    warnings: list[str] = []
    if not enabled_flag:
        return [], ['live API disabled by default (pass --use-live-api and REDDIT_ENABLE_LIVE_API=true)']

    if os.getenv('REDDIT_ENABLE_LIVE_API', '').lower() != 'true':
        warnings.append('REDDIT_ENABLE_LIVE_API is not true; refusing live collection')
        return [], warnings

    required = ['REDDIT_CLIENT_ID', 'REDDIT_CLIENT_SECRET', 'REDDIT_USER_AGENT']
    missing = [k for k in required if not os.getenv(k)]
    if missing:
        return [], [f'missing credentials: {", ".join(missing)}']

    return [], ['live collector not implemented in MVP; use fixture mode for now']
