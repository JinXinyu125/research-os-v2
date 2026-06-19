"""Output safety validation for annotation-first workflows."""

from __future__ import annotations

from typing import Any, Iterable

REQUIRED_PAPER_HEADINGS = (
    "## Abstract",
    "## Methods",
    "## Results",
    "## Limitations",
    "## Key Insights (User Notes Only)",
    "## Annotations",
    "## Research Ideas (User Provided Only)",
    "## Tags",
)

GENERATED_SUMMARY_MARKERS = (
    "ai-generated summary",
    "generated summary",
    "summary:",
    "summarized",
)


def format_annotation(annotation: dict[str, Any]) -> str:
    """Return the exact annotation display string required by Phase 1."""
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


def phase1_allowed_texts(zotero_item: dict[str, Any]) -> set[str]:
    """Collect exact source strings allowed to appear as Phase 1 content."""
    allowed: set[str] = {
        str(zotero_item.get("title") or "Untitled"),
        str(zotero_item.get("abstract") or ""),
    }
    allowed.update(str(note) for note in zotero_item.get("notes") or [] if isinstance(note, str))
    allowed.update(str(tag) for tag in zotero_item.get("tags") or [] if isinstance(tag, str))
    for annotation in zotero_item.get("annotations") or []:
        if isinstance(annotation, dict) and isinstance(annotation.get("text"), str):
            allowed.add(annotation["text"])
            allowed.add(format_annotation(annotation))
    return {item for item in allowed if item}


def _content_lines(md_output: str) -> list[str]:
    lines: list[str] = []
    for raw_line in md_output.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("## "):
            continue
        if line.startswith("# "):
            lines.append(line[2:].strip())
            continue
        if line.startswith("- "):
            lines.append(line[2:].strip())
            continue
        if line.startswith("* "):
            lines.append(line[2:].strip())
            continue
        lines.append(line)
    return lines


def validate_output(
    md_output: str,
    source_texts: Iterable[str] | None = None,
    annotations: Iterable[dict[str, Any]] | None = None,
) -> bool:
    """Validate markdown output and raise ValueError on safety violations.

    When source_texts are provided, every non-heading content line must match an
    input string exactly, except for required annotation metadata formatting.
    """
    missing = [heading for heading in REQUIRED_PAPER_HEADINGS if heading not in md_output]
    if missing:
        raise ValueError(f"Missing required paper sections: {', '.join(missing)}")

    lowered = md_output.casefold()
    for marker in GENERATED_SUMMARY_MARKERS:
        if marker in lowered:
            raise ValueError(f"Generated summary marker found: {marker}")

    if annotations is not None:
        for annotation in annotations:
            formatted = format_annotation(annotation)
            if formatted and f"- {formatted}" not in md_output:
                raise ValueError(f"Annotation was not preserved exactly: {formatted}")

    if source_texts is not None:
        allowed = {text for text in source_texts if text}
        for line in _content_lines(md_output):
            if line not in allowed:
                raise ValueError(f"Output contains text not present in inputs: {line}")

    return True


def _has_source_file(item: dict[str, Any]) -> bool:
    return bool(item.get("source_file") or item.get("source_files") or item.get("supporting_files"))


def validate_phase2_traceability(gaps: list[dict[str, Any]], ideas: list[dict[str, Any]]) -> bool:
    """Reject Phase 2 outputs that lack source-file traceability."""
    for gap in gaps:
        if not _has_source_file(gap):
            raise ValueError(f"Research gap lacks source files: {gap.get('gap', '')}")
    for idea in ideas:
        if not _has_source_file(idea):
            raise ValueError(f"Research idea lacks source files: {idea.get('idea', '')}")
    return True
