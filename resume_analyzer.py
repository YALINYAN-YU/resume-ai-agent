"""LLM-backed JD analysis and resume–JD alignment."""

from __future__ import annotations

import os

from config import OPENAI_MODEL, PROMPT_JD_ANALYSIS, PROMPT_RESUME_MATCH
from openai_chat import chat_completions_create
from utils import read_text


def _model() -> str:
    return os.environ.get("OPENAI_MODEL", OPENAI_MODEL)


def analyze_job_description(job_description: str) -> str:
    template = read_text(PROMPT_JD_ANALYSIS)
    user_content = template.format(job_description=job_description)
    resp = chat_completions_create(
        model=_model(),
        messages=[
            {
                "role": "system",
                "content": "You extract structured insights from job descriptions.",
            },
            {"role": "user", "content": user_content},
        ],
        temperature=0.2,
    )
    return (resp.choices[0].message.content or "").strip()


def match_resume_to_jd(
    master_resume: str,
    job_description: str,
    jd_analysis: str,
) -> str:
    template = read_text(PROMPT_RESUME_MATCH)
    user_content = template.format(
        master_resume=master_resume,
        job_description=job_description,
        jd_analysis=jd_analysis,
    )
    resp = chat_completions_create(
        model=_model(),
        messages=[
            {
                "role": "system",
                "content": "You compare a resume to a job and list gaps and strengths.",
            },
            {"role": "user", "content": user_content},
        ],
        temperature=0.2,
    )
    return (resp.choices[0].message.content or "").strip()
