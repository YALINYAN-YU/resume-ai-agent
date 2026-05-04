"""LLM-backed tailored resume generation (Markdown)."""

from __future__ import annotations

import os

from config import OPENAI_MODEL, PROMPT_RESUME_TAILOR
from openai_chat import chat_completions_create
from utils import read_text


def _model() -> str:
    return os.environ.get("OPENAI_MODEL", OPENAI_MODEL)


def tailor_resume_markdown(
    master_resume: str,
    job_description: str,
    jd_analysis: str,
    resume_match: str,
    skill_rules: str,
) -> str:
    template = read_text(PROMPT_RESUME_TAILOR)
    user_content = template.format(
        master_resume=master_resume,
        job_description=job_description,
        jd_analysis=jd_analysis,
        resume_match=resume_match,
        skill_rules=skill_rules,
    )
    resp = chat_completions_create(
        model=_model(),
        messages=[
            {
                "role": "system",
                "content": (
                    "You rewrite resumes in Markdown for a specific role. "
                    "Follow the user's skill rules exactly."
                ),
            },
            {"role": "user", "content": user_content},
        ],
        temperature=0.4,
    )
    return (resp.choices[0].message.content or "").strip()
