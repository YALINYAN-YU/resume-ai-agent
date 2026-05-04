"""Pydantic v1 models for structured payloads."""

from __future__ import annotations

from pydantic import BaseModel


class TailorResumeResult(BaseModel):
    markdown_resume: str
    jd_analysis: str
    resume_match: str

    class Config:
        extra = "forbid"
