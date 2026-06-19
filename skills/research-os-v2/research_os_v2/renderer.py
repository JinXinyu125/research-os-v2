"""Markdown renderers for Obsidian paper notes and reports."""

from __future__ import annotations

from typing import Any

PAPER_SECTION_ORDER = (
    ("abstract", "Abstract"),
    ("methods", "Methods"),
    ("results", "Results"),
    ("limitations", "Limitations"),
    ("key_insights", "Key Insights (User Notes Only)"),
    ("annotations", "Annotations"),
    ("research_ideas", "Research Ideas (User Provided Only)"),
    ("tags", "Tags"),
)

REPORT_SECTION_TITLES = (
    "1. Concept Map",
    "2. Cross-Paper Patterns",
    "3. Repeated Methods",
    "4. Repeated Findings",
    "5. Shared Limitations",
    "6. Contradictions or Tensions",
    "7. Research Gaps",
    "8. Research Ideas",
    "9. Evidence Index",
)


def _render_lines(lines: list[str]) -> str:
    return "\n".join(f"- {line}" for line in lines if line)


def render_paper_markdown(section_map: dict[str, Any]) -> str:
    """Render a paper note using the exact required section structure."""
    title = str(section_map.get("title") or "Untitled")
    output: list[str] = [f"# {title}", ""]

    for key, heading in PAPER_SECTION_ORDER:
        output.append(f"## {heading}")
        value = section_map.get(key, "")
        if isinstance(value, list):
            text = _render_lines([str(item) for item in value])
        else:
            text = str(value or "")
        if text:
            output.append("")
            output.append(text)
        output.append("")

    return "\n".join(output).rstrip() + "\n"


def _render_report_items(items: list[dict[str, Any]], empty_text: str) -> str:
    if not items:
        return empty_text
    lines: list[str] = []
    for item in items:
        statement = (
            item.get("concept")
            or item.get("pattern")
            or item.get("tension")
            or item.get("gap")
            or item.get("idea")
            or item.get("text")
            or ""
        )
        files = item.get("source_files") or item.get("supporting_files") or []
        evidence = item.get("supporting_text") or item.get("evidence") or item.get("evidence_snippets") or []
        suffix = f" Sources: {', '.join(files)}." if files else ""
        lines.append(f"* {statement}{suffix}")
        for snippet in evidence[:3]:
            lines.append(f"  Evidence: {snippet}")
    return "\n".join(lines)


def render_research_gap_report(
    concepts: list[dict[str, Any]],
    patterns: list[dict[str, Any]],
    contradictions: list[dict[str, Any]],
    gaps: list[dict[str, Any]],
    ideas: list[dict[str, Any]],
    evidence_units: list[dict[str, Any]],
) -> str:
    """Render the fixed Phase 2 research report."""
    empty = "Insufficient evidence in current Obsidian notes."
    repeated_methods = [p for p in patterns if p.get("section") == "Methods"]
    repeated_findings = [p for p in patterns if p.get("section") == "Results"]
    shared_limitations = [p for p in patterns if p.get("section") == "Limitations"]

    sections = {
        "1. Concept Map": _render_report_items(concepts, empty),
        "2. Cross-Paper Patterns": _render_report_items(patterns, empty),
        "3. Repeated Methods": _render_report_items(repeated_methods, empty),
        "4. Repeated Findings": _render_report_items(repeated_findings, empty),
        "5. Shared Limitations": _render_report_items(shared_limitations, empty),
        "6. Contradictions or Tensions": _render_report_items(contradictions, empty),
        "7. Research Gaps": _render_report_items(gaps, empty),
        "8. Research Ideas": _render_report_items(ideas, empty),
        "9. Evidence Index": _render_report_items(evidence_units, empty),
    }

    lines = ["# Research Gap Report", ""]
    for title in REPORT_SECTION_TITLES:
        lines.append(f"## {title}")
        lines.append("")
        lines.append(sections[title])
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
