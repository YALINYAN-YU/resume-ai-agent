"""Project paths and defaults."""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_ROOT / "output"
DATA_DIR = PROJECT_ROOT / "data"
PROMPTS_DIR = PROJECT_ROOT / "prompts"
SKILLS_DIR = PROJECT_ROOT / "skills"

DEFAULT_MASTER_RESUME = DATA_DIR / "master_resume.txt"
DEFAULT_SAMPLE_JD = DATA_DIR / "sample_jd.txt"
SKILL_RULES_PATH = SKILLS_DIR / "SKILL.md"

PROMPT_JD_ANALYSIS = PROMPTS_DIR / "jd_analysis_prompt.txt"
PROMPT_RESUME_MATCH = PROMPTS_DIR / "resume_match_prompt.txt"
PROMPT_RESUME_TAILOR = PROMPTS_DIR / "resume_tailor_prompt.txt"

TAILORED_RESUME_MD = OUTPUT_DIR / "tailored_resume.md"
TAILORED_RESUME_PDF = OUTPUT_DIR / "tailored_resume.pdf"

OPENAI_MODEL = "gpt-4o-mini"
