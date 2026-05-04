# Resume Tailoring Agent

CLI tool that reads a job description (URL or local file), analyzes it with an LLM, compares it to your master resume, and writes a tailored Markdown resume plus a PDF.

## Setup

Python **3.9+** recommended.

```bash
cd /path/to/this/repo
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and set `OPENAI_API_KEY`.

### Pinned dependencies

The project is tested against this stack (see `requirements.txt`):

- `openai==1.29.0` — chat calls use the module-level client (`openai.api_key` + `openai.chat.completions.create` via `openai_chat.py`), compatible with this SDK version.
- `pydantic==1.10.13` — `schemas.TailorResumeResult` uses Pydantic v1 (`Config` class, `.dict()`).
- `markdown==3.5.2` + `beautifulsoup4==4.12.3` + `reportlab==4.2.0` — Markdown is converted to HTML, then to PDF with **ReportLab only** (no WeasyPrint).
- `tenacity==8.2.3` — retries on rate limits and connection errors for OpenAI requests.

## Usage

```bash
python main.py
python main.py --jd-url "https://example.com/job"
python main.py --jd-file data/sample_jd.txt
python main.py --jd-file path/to/jd.txt --open
```

With no arguments, the CLI uses `data/sample_jd.txt` as the job description. Do not pass both `--jd-url` and `--jd-file`.

Outputs:

- `output/tailored_resume.md`
- `output/tailored_resume.pdf`

## Project layout

| Path | Role |
|------|------|
| `main.py` | CLI entry (`python main.py`) |
| `config.py` | Paths and defaults |
| `schemas.py` | Pydantic v1 models for outputs |
| `openai_chat.py` | `openai.chat.completions.create` + Tenacity retries |
| `agent.py` | `ResumeTailoringAgent` pipeline |
| `jd_fetcher.py` | HTTP fetch for JD URLs |
| `jd_parser.py` | HTML/plain text normalization |
| `resume_analyzer.py` | JD analysis and resume–JD match (OpenAI) |
| `resume_writer.py` | Tailored Markdown resume (OpenAI) |
| `pdf_generator.py` | Markdown → HTML (`markdown`) → PDF (ReportLab) |
| `utils.py` | Shared helpers |
| `prompts/*.txt` | Prompt templates |
| `skills/SKILL.md` | Honesty and formatting rules for the writer |
| `data/` | Sample JD and master resume |

## Configuration

Optional environment variable:

- `OPENAI_MODEL` — defaults to `gpt-4o-mini` (see `config.py`).

If PDF generation fails, the Markdown file in `output/` is still written.
