"""Orchestrates JD ingestion, analysis, and resume tailoring."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import openai

from config import PROJECT_ROOT
from jd_fetcher import fetch_url
from jd_parser import parse_job_description
from resume_analyzer import analyze_job_description, match_resume_to_jd
from resume_writer import tailor_resume_markdown
from schemas import TailorResumeResult
from utils import read_text


def _resolve_path(path: str | Path) -> Path:
    p = Path(path)
    if not p.is_absolute():
        p = PROJECT_ROOT / p
    return p


class ResumeTailoringAgent:
    def __init__(
        self,
        openai_api_key: str,
        master_resume_path: str | Path,
        skill_rules_path: str | Path,
    ) -> None:
        openai.api_key = openai_api_key
        self._master_resume_path = _resolve_path(master_resume_path)
        self._skill_rules_path = _resolve_path(skill_rules_path)

    def fetch_and_parse_job_description_from_url(self, url: str) -> str:
        raw, ctype = fetch_url(url)
        return parse_job_description(raw, ctype)

    def load_job_description_from_file(self, path: str | Path) -> str:
        p = _resolve_path(path)
        text = read_text(p)
        return parse_job_description(text, content_type="text/plain")

    def tailor_resume(self, job_description: str) -> dict[str, Any]:
        master = read_text(self._master_resume_path)
        skill_rules = read_text(self._skill_rules_path)

        jd_analysis = analyze_job_description(job_description)
        resume_match = match_resume_to_jd(master, job_description, jd_analysis)
        markdown_resume = tailor_resume_markdown(
            master,
            job_description,
            jd_analysis,
            resume_match,
            skill_rules,
        )
        return TailorResumeResult(
            markdown_resume=markdown_resume,
            jd_analysis=jd_analysis,
            resume_match=resume_match,
        ).dict()
