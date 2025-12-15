"""Lightweight AI helper stubs (replace with real integrations later)."""
from __future__ import annotations

import re
from typing import List

from flask import current_app


def summarize_text(text: str, max_words: int | None = None) -> str:
    """Very small heuristic summarizer until a real model/API is plugged in."""
    if not text:
        return ""
    limit = max_words or current_app.config.get("NEWS_SUMMARY_WORDS", 60)
    words = re.split(r"\s+", text.strip())
    if len(words) <= limit:
        return text.strip()
    return " ".join(words[:limit]) + "…"


def auto_tag_from_text(text: str) -> List[str]:
    lower = text.lower()
    tags = []
    if any(word in lower for word in ["festival", "fair", "mela"]):
        tags.append("festival")
    if any(word in lower for word in ["agri", "crop", "farm", "field"]):
        tags.append("agriculture")
    if any(word in lower for word in ["temple", "mandir", "heritage"]):
        tags.append("heritage")
    if not tags:
        tags.append("community")
    return tags


def moderate_image_stub(filename: str) -> bool:
    """Placeholder moderation hook. Returns True if the image is acceptable."""
    _ = filename
    return not current_app.config.get("ENABLE_IMAGE_MODERATION", False)
