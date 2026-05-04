"""CLI entry point for the resume tailoring agent."""

from __future__ import annotations

import argparse
import os
import webbrowser
from typing import Optional

from dotenv import load_dotenv

from agent import ResumeTailoringAgent
from config import (
    DEFAULT_MASTER_RESUME,
    DEFAULT_SAMPLE_JD,
    TAILORED_RESUME_MD,
    TAILORED_RESUME_PDF,
)
from pdf_generator import generate_pdf_from_markdown
from utils import ensure_output_dirs, print_banner, write_text


def main() -> None:
    print_banner()

    parser = argparse.ArgumentParser(
        description="AI agent to tailor your resume for a target job description."
    )
    parser.add_argument(
        "--jd-url",
        type=str,
        default=None,
        help="URL of the job description",
    )
    parser.add_argument(
        "--jd-file",
        type=str,
        default=None,
        help="Path to local job description file (default: data/sample_jd.txt if omitted)",
    )
    parser.add_argument(
        "--open",
        action="store_true",
        help="Open resulting PDF after generation",
    )
    args = parser.parse_args()

    if args.jd_url and args.jd_file:
        parser.error("Specify at most one of --jd-url or --jd-file.")

    jd_url: Optional[str] = args.jd_url
    jd_file: Optional[str] = args.jd_file
    if not jd_url and not jd_file:
        jd_file = str(DEFAULT_SAMPLE_JD)

    ensure_output_dirs()

    load_dotenv()
    openai_api_key = os.environ.get("OPENAI_API_KEY")
    if not openai_api_key:
        print("Error: OPENAI_API_KEY not set in the environment or .env file.")
        raise SystemExit(1)

    agent = ResumeTailoringAgent(
        openai_api_key=openai_api_key,
        master_resume_path=DEFAULT_MASTER_RESUME,
        skill_rules_path="skills/SKILL.md",
    )

    if jd_url:
        job_description = agent.fetch_and_parse_job_description_from_url(jd_url)
    else:
        assert jd_file is not None
        job_description = agent.load_job_description_from_file(jd_file)

    if not job_description or not job_description.strip():
        print("No job description content found. Exiting.")
        raise SystemExit(1)

    result = agent.tailor_resume(job_description)

    md_path = str(TAILORED_RESUME_MD)
    pdf_path = str(TAILORED_RESUME_PDF)
    write_text(md_path, result["markdown_resume"])

    try:
        generate_pdf_from_markdown(md_path, pdf_path)
        print(f"Tailored resume saved: {md_path}, {pdf_path}")
    except Exception as e:
        print(f"Failed to generate PDF: {e}")

    if args.open:
        abs_pdf = os.path.abspath(pdf_path)
        webbrowser.open(f"file://{abs_pdf}")


if __name__ == "__main__":
    main()
