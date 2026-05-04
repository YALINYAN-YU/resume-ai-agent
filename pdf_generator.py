"""Render Markdown resume to PDF: markdown → HTML → ReportLab (no WeasyPrint)."""

from __future__ import annotations

import re
from pathlib import Path
from xml.sax.saxutils import escape

import markdown
from bs4 import BeautifulSoup, NavigableString, Tag
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

_MD_EXTENSIONS = ["extra", "nl2br"]


def _build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    body = ParagraphStyle(
        "ResumeBody",
        parent=base["Normal"],
        fontName="Times-Roman",
        fontSize=10.5,
        leading=13,
        alignment=TA_LEFT,
        spaceAfter=4,
    )
    bullet = ParagraphStyle(
        "ResumeBullet",
        parent=body,
        leftIndent=14,
        firstLineIndent=-14,
        spaceAfter=2,
    )
    quote = ParagraphStyle(
        "ResumeQuote",
        parent=body,
        fontName="Times-Italic",
        leftIndent=18,
        rightIndent=12,
        spaceAfter=6,
    )
    pre = ParagraphStyle(
        "ResumePre",
        parent=body,
        fontName="Courier",
        fontSize=9,
        leading=11,
        spaceAfter=6,
    )
    return {
        "body": body,
        "h1": ParagraphStyle(
            "ResumeH1",
            parent=base["Heading1"],
            fontName="Times-Bold",
            fontSize=18,
            leading=22,
            spaceAfter=8,
            spaceBefore=0,
        ),
        "h2": ParagraphStyle(
            "ResumeH2",
            parent=base["Heading2"],
            fontName="Times-Bold",
            fontSize=12,
            leading=15,
            spaceBefore=10,
            spaceAfter=6,
        ),
        "h3": ParagraphStyle(
            "ResumeH3",
            parent=base["Heading3"],
            fontName="Times-Bold",
            fontSize=10.5,
            leading=13,
            spaceBefore=6,
            spaceAfter=4,
        ),
        "bullet": bullet,
        "quote": quote,
        "pre": pre,
    }


def _heading_style_key(tag_name: str) -> str:
    n = tag_name.lower()
    if n == "h1":
        return "h1"
    if n == "h2":
        return "h2"
    return "h3"


def _children_to_markup(node: Tag) -> str:
    """Map inline HTML under a tag to ReportLab Paragraph markup."""
    parts: list[str] = []
    for child in node.children:
        if isinstance(child, NavigableString):
            parts.append(escape(str(child).replace("\n", " ")))
            continue
        if not isinstance(child, Tag):
            continue
        cn = child.name.lower()
        if cn in ("b", "strong"):
            parts.append("<b>" + _children_to_markup(child) + "</b>")
        elif cn in ("i", "em"):
            parts.append("<i>" + _children_to_markup(child) + "</i>")
        elif cn == "br":
            parts.append("<br/>")
        elif cn == "code":
            parts.append(
                '<font face="Courier">' + escape(child.get_text()) + "</font>"
            )
        elif cn == "a":
            parts.append(_children_to_markup(child))
        elif cn == "span":
            parts.append(_children_to_markup(child))
        elif cn == "p":
            parts.append(_children_to_markup(child))
        else:
            parts.append(escape(child.get_text()))
    return "".join(parts)


def _flowables_from_element(child: Tag | NavigableString, styles: dict[str, ParagraphStyle]) -> list:
    story: list = []
    if isinstance(child, NavigableString):
        t = str(child).strip()
        if t:
            story.append(Paragraph(escape(t), styles["body"]))
        return story
    if not isinstance(child, Tag):
        return story

    nm = child.name.lower()
    if nm in ("h1", "h2", "h3", "h4", "h5", "h6"):
        sk = _heading_style_key(nm)
        story.append(Paragraph(_children_to_markup(child), styles[sk]))
        return story
    if nm == "p":
        inner = _children_to_markup(child).strip()
        if inner:
            story.append(Paragraph(inner, styles["body"]))
        return story
    if nm == "ul":
        for li in child.find_all("li", recursive=False):
            inner = _children_to_markup(li).strip()
            if inner:
                story.append(
                    Paragraph("\u2022 " + inner, styles["bullet"]),
                )
        story.append(Spacer(1, 0.06 * inch))
        return story
    if nm == "ol":
        for idx, li in enumerate(child.find_all("li", recursive=False), start=1):
            inner = _children_to_markup(li).strip()
            if inner:
                story.append(
                    Paragraph(f"{idx}. " + inner, styles["bullet"]),
                )
        story.append(Spacer(1, 0.06 * inch))
        return story
    if nm == "hr":
        story.append(Spacer(1, 0.12 * inch))
        return story
    if nm == "blockquote":
        inner = _children_to_markup(child).strip()
        if inner:
            story.append(Paragraph(inner, styles["quote"]))
        return story
    if nm == "pre":
        story.append(Paragraph(escape(child.get_text()), styles["pre"]))
        return story
    if nm in ("div", "section", "article"):
        for sub in child.children:
            story.extend(_flowables_from_element(sub, styles))
        return story
    txt = child.get_text(separator=" ", strip=True)
    if txt:
        story.append(Paragraph(escape(txt), styles["body"]))
    return story


def _html_to_flowables(html: str) -> list:
    styles = _build_styles()
    soup = BeautifulSoup(f"<div>{html}</div>", "html.parser")
    root = soup.div
    if root is None:
        return []
    story: list = []
    for child in root.children:
        story.extend(_flowables_from_element(child, styles))
    return story


def _markdown_plain_fallback(md_text: str) -> list:
    """Minimal fallback if HTML pipeline yields nothing."""
    styles = _build_styles()
    story: list = []
    for para in re.split(r"\n\s*\n", md_text.strip()):
        lines = [ln.strip() for ln in para.splitlines() if ln.strip()]
        if not lines:
            continue
        text = " ".join(lines)
        story.append(Paragraph(escape(text), styles["body"]))
    return story


def generate_pdf_from_markdown(md_path: str | Path, pdf_path: str | Path) -> None:
    md_path = Path(md_path)
    pdf_path = Path(pdf_path)
    md_text = md_path.read_text(encoding="utf-8")
    html = markdown.markdown(md_text, extensions=_MD_EXTENSIONS)
    story = _html_to_flowables(html)
    if not story:
        story = _markdown_plain_fallback(md_text)
    if not story:
        story = [Spacer(1, 0.2 * inch)]
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )
    doc.build(story)
