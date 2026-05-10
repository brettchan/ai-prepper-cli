from __future__ import annotations

import re
from pathlib import Path

try:
    import tiktoken
except ImportError:  # pragma: no cover - fallback for environments before install
    tiktoken = None


def slugify_filename(value: str) -> str:
    base = Path(value).name
    base = re.sub(r"[^\w\-.]+", "_", base, flags=re.UNICODE)
    return base.strip("._") or "source"


def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    if tiktoken is None:
        return max(1, len(text) // 4)
    try:
        encoding = tiktoken.get_encoding("cl100k_base")
        return len(encoding.encode(text, disallowed_special=()))
    except Exception:
        return max(1, len(text) // 4)


def tail_by_tokens(text: str, token_limit: int) -> str:
    if token_limit <= 0 or not text:
        return ""
    if tiktoken is None:
        return text[-(token_limit * 4) :]
    try:
        encoding = tiktoken.get_encoding("cl100k_base")
        tokens = encoding.encode(text, disallowed_special=())
        if len(tokens) <= token_limit:
            return text
        return encoding.decode(tokens[-token_limit:])
    except Exception:
        return text[-(token_limit * 4) :]
