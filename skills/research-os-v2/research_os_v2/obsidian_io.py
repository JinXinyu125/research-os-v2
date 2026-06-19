"""Filesystem IO for Obsidian vault outputs."""

from __future__ import annotations

import re
from pathlib import Path


def sanitize_filename(title: str) -> str:
    """Create a safe Markdown filename from a paper title."""
    sanitized = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", title).strip()
    sanitized = re.sub(r"\s+", " ", sanitized)
    sanitized = sanitized.strip(" .")
    if not sanitized:
        sanitized = "Untitled"
    return sanitized[:120] + ".md"


def write_obsidian_note(markdown_text: str, output_path: str | Path) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(markdown_text, encoding="utf-8")
    return path


def write_research_gap_report(report_text: str, vault_path: str | Path) -> Path:
    output_dir = Path(vault_path) / "Research_Output"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "research_gap_report.md"
    output_path.write_text(report_text, encoding="utf-8")
    return output_path
