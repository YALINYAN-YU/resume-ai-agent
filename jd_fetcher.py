"""Fetch raw job description content from a URL."""

from __future__ import annotations

from typing import Optional

import requests


def fetch_url(url: str, timeout: int = 30) -> tuple[str, Optional[str]]:
    """
    Return (body_text_or_bytes_decoded, content_type).
    Raises on HTTP errors.
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (compatible; ResumeTailorBot/1.0; "
            "+https://example.com/bot)"
        )
    }
    resp = requests.get(url, headers=headers, timeout=timeout)
    resp.raise_for_status()
    ctype = resp.headers.get("Content-Type", "").split(";")[0].strip() or None
    resp.encoding = resp.apparent_encoding or "utf-8"
    return resp.text, ctype
