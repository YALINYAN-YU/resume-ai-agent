"""Shared helpers."""

from __future__ import annotations

from pathlib import Path


def ensure_output_dirs() -> None:
    from config import OUTPUT_DIR

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def print_banner() -> None:
    print(
        "\n".join(
            [
                "",
                "  Resume Tailoring Agent",
                "  ----------------------",
                "",
            ]
        )
    )


def read_text(path: str | Path) -> str:
    p = Path(path)
    return p.read_text(encoding="utf-8")


def write_text(path: str | Path, content: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
