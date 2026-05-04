"""Normalize job description text from HTML or plain text."""

from __future__ import annotations

import re
from html import unescape
from typing import Optional

from bs4 import BeautifulSoup


def _strip_extra_ws(text: str) -> str:
    text = unescape(text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def parse_job_description(raw: str, content_type: Optional[str] = None) -> str:
    """
    If content looks like HTML (or content_type says html), extract visible text.
    Otherwise treat as plain text.
    """
    ct = (content_type or "").lower()
    looks_html = "<html" in raw.lower() or "<body" in raw.lower() or bool(
        re.search(r"<(div|p|span|section|article|li)\b", raw, re.I)
    )
    if "html" in ct or looks_html:
        soup = BeautifulSoup(raw, "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        text = soup.get_text(separator="\n")
        return _strip_extra_ws(text)
    return _strip_extra_ws(raw)
