from __future__ import annotations

import json
import re


def safe_parse_json(text: str) -> dict:
    """thinking 태그와 마크다운 코드블록을 제거 후 JSON 파싱."""
    text = re.sub(r"<think(?:ing)?>[\s\S]*?</think(?:ing)?>", "", text, flags=re.IGNORECASE)
    text = re.sub(r"```(?:json)?\s*([\s\S]*?)```", r"\1", text).strip()
    return json.loads(text)


def truncate_abstract(abstract: str, max_chars: int = 800) -> str:
    if len(abstract) <= max_chars:
        return abstract
    return abstract[:max_chars].rsplit(" ", 1)[0] + "…"


def clean_title(title: str) -> str:
    return re.sub(r"\s+", " ", title).strip()
