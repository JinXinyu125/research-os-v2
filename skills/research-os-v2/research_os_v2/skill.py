"""Public interface for the Zotero Obsidian research workflow."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .classifier import classify_section
from .obsidian_io import sanitize_filename, write_obsidian_note
from .renderer import render_paper_markdown
from .research_reasoning import analyze_obsidian_for_research_gaps
from .zotero_parser import normalize_zotero_item


def _annotation_line(annotation: dict[str, Any]) -> str:
    text = str(annotation.get("text") or "")
    page = annotation.get("page")
    annotation_type = annotation.get("type")
    meta: list[str] = []
    if page not in (None, ""):
        meta.append(f"p. {page}")
    if annotation_type:
        meta.append(str(annotation_type))
    if meta:
        return f"[{' | '.join(meta)}] {text}"
    return text


def build_section_map(zotero_item: dict[str, Any]) -> dict[str, Any]:
    """Place notes and annotations into the required strict sections."""
    section_map: dict[str, Any] = {
        "title": zotero_item.get("title") or "Untitled",
        "abstract": zotero_item.get("abstract") or "",
        "methods": [],
        "results": [],
        "limitations": [],
        "key_insights": [],
        "annotations": [],
        "research_ideas": [],
        "tags": list(zotero_item.get("tags") or []),
    }

    for note in zotero_item.get("notes") or []:
        if not isinstance(note, str) or not note:
            continue
        section_map[classify_section(note)].append(note)

    for annotation in zotero_item.get("annotations") or []:
        if not isinstance(annotation, dict):
            continue
        text = annotation.get("text")
        if not isinstance(text, str) or not text:
            continue
        section_map[classify_section(text)].append(text)
        section_map["annotations"].append(_annotation_line(annotation))

    return section_map


def export_zotero_to_obsidian(items: list[dict[str, Any]], vault_path: str | Path) -> list[Path]:
    """Run the Phase 1 deterministic Zotero to Obsidian export pipeline."""
    papers_dir = Path(vault_path) / "Papers"
    papers_dir.mkdir(parents=True, exist_ok=True)
    written_paths: list[Path] = []

    for raw_item in items:
        normalized = normalize_zotero_item(raw_item)
        section_map = build_section_map(normalized)
        markdown_text = render_paper_markdown(section_map)
        output_path = papers_dir / sanitize_filename(str(section_map["title"]))
        written_paths.append(write_obsidian_note(markdown_text, output_path))

    return written_paths
