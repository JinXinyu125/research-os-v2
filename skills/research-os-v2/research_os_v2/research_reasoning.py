"""Deterministic Obsidian note analysis for research gap reports."""

from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path
from typing import Any

from .obsidian_io import write_research_gap_report
from .renderer import render_research_gap_report
from .validator import validate_phase2_traceability

SECTION_HEADINGS = {
    "Abstract": "abstract",
    "Methods": "methods",
    "Results": "results",
    "Limitations": "limitations",
    "Key Insights (User Notes Only)": "key_insights",
    "Annotations": "annotations",
    "Research Ideas (User Provided Only)": "research_ideas",
    "Tags": "tags",
}

SECTION_DISPLAY = {
    "methods": "Methods",
    "results": "Results",
    "limitations": "Limitations",
    "key_insights": "Key Insights",
    "annotations": "Annotations",
    "research_ideas": "Research Ideas",
    "tags": "Tags",
}

STOPWORDS = {
    "the",
    "and",
    "for",
    "with",
    "that",
    "this",
    "from",
    "were",
    "was",
    "are",
    "has",
    "have",
    "had",
    "paper",
    "study",
    "using",
    "used",
    "notes",
}

NEGATIVE_TERMS = ("no association", "not significant", "unclear", "not clear", "lack", "insufficient")
POSITIVE_TERMS = ("associated", "significant", "increased", "decreased", "improved", "reduced", "correlated")


def read_obsidian_paper_notes(vault_path: str | Path) -> list[dict[str, Any]]:
    papers_dir = Path(vault_path) / "Papers"
    if not papers_dir.exists():
        return []
    return [
        parse_paper_note(path.read_text(encoding="utf-8"), path.name)
        for path in sorted(papers_dir.glob("*.md"))
    ]


def _clean_entry(line: str) -> str:
    stripped = line.strip()
    if stripped.startswith("* ") or stripped.startswith("- "):
        return stripped[2:].strip()
    return stripped


def parse_paper_note(markdown_text: str, filename: str) -> dict[str, Any]:
    title = filename.removesuffix(".md")
    sections: dict[str, list[str]] = {key: [] for key in SECTION_HEADINGS.values()}
    current_key: str | None = None

    for raw_line in markdown_text.splitlines():
        line = raw_line.rstrip()
        if line.startswith("# ") and not line.startswith("## "):
            title = line[2:].strip() or title
            continue
        if line.startswith("## "):
            current_key = SECTION_HEADINGS.get(line[3:].strip())
            continue
        if current_key is not None and line.strip():
            sections[current_key].append(_clean_entry(line))

    return {
        "title": title,
        "filename": filename,
        **sections,
    }


def _concept_candidates(text: str) -> set[str]:
    concepts: set[str] = set()
    for phrase in re.findall(r"\b[A-Z][A-Za-z0-9-]*(?:\s+[A-Z][A-Za-z0-9-]*){0,3}\b", text):
        if len(phrase) > 2:
            concepts.add(phrase)
    for token in re.findall(r"\b[A-Za-z][A-Za-z0-9-]{3,}\b", text):
        lowered = token.casefold()
        if lowered not in STOPWORDS:
            concepts.add(lowered)
    return concepts


def extract_concepts(parsed_notes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, dict[str, Any]] = {}
    for note in parsed_notes:
        filename = note["filename"]
        for section_key in SECTION_DISPLAY:
            for text in note.get(section_key, []):
                for concept in _concept_candidates(text):
                    entry = grouped.setdefault(
                        concept,
                        {"concept": concept, "source_files": [], "supporting_text": []},
                    )
                    if filename not in entry["source_files"]:
                        entry["source_files"].append(filename)
                    if text not in entry["supporting_text"]:
                        entry["supporting_text"].append(text)

    return sorted(grouped.values(), key=lambda item: (-len(item["source_files"]), item["concept"]))


def build_evidence_units(parsed_notes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    evidence_units: list[dict[str, Any]] = []
    for note in parsed_notes:
        filename = note["filename"]
        for section_key, section_name in SECTION_DISPLAY.items():
            for text in note.get(section_key, []):
                if not text:
                    continue
                evidence_units.append(
                    {
                        "source_file": filename,
                        "source_files": [filename],
                        "section": section_name,
                        "text": text,
                        "concepts": sorted(_concept_candidates(text)),
                    }
                )
    return evidence_units


def _signature(text: str) -> str:
    words = [
        word.casefold()
        for word in re.findall(r"\b[A-Za-z][A-Za-z0-9-]{3,}\b", text)
        if word.casefold() not in STOPWORDS
    ]
    return " ".join(sorted(set(words))[:6])


def detect_cross_paper_patterns(evidence_units: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for unit in evidence_units:
        section = unit["section"]
        if section not in {"Methods", "Results", "Limitations", "Key Insights", "Annotations"}:
            continue
        for concept in unit.get("concepts", []):
            grouped[(section, concept.casefold())].append(unit)
        signature = _signature(unit["text"])
        if signature:
            grouped[(section, signature)].append(unit)

    patterns: list[dict[str, Any]] = []
    seen: set[tuple[str, str, tuple[str, ...]]] = set()
    for (section, concept), units in grouped.items():
        files = sorted({unit["source_file"] for unit in units})
        if len(files) < 2:
            continue
        evidence = [unit["text"] for unit in units[:4]]
        key = (section, concept, tuple(files))
        if key in seen:
            continue
        seen.add(key)
        patterns.append(
            {
                "pattern": f"Repeated {section.lower()} evidence around '{concept}'.",
                "section": section,
                "supporting_files": files,
                "evidence": evidence,
            }
        )

    return sorted(patterns, key=lambda item: (item["section"], item["pattern"]))


def _polarity(text: str) -> str | None:
    lowered = text.casefold()
    if any(term in lowered for term in NEGATIVE_TERMS):
        return "negative_or_uncertain"
    if any(term in lowered for term in POSITIVE_TERMS):
        return "positive"
    return None


def detect_contradictions(evidence_units: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_concept: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for unit in evidence_units:
        if unit["section"] != "Results":
            continue
        polarity = _polarity(unit["text"])
        if not polarity:
            continue
        for concept in unit.get("concepts", []):
            by_concept[concept.casefold()].append({**unit, "polarity": polarity})

    contradictions: list[dict[str, Any]] = []
    for concept, units in by_concept.items():
        files = sorted({unit["source_file"] for unit in units})
        polarities = {unit["polarity"] for unit in units}
        if len(files) >= 2 and {"positive", "negative_or_uncertain"}.issubset(polarities):
            contradictions.append(
                {
                    "tension": f"Possible tension in results involving '{concept}'.",
                    "supporting_files": files,
                    "evidence": [unit["text"] for unit in units[:4]],
                    "uncertainty_level": "medium",
                }
            )
    return contradictions


def detect_research_gaps(
    patterns: list[dict[str, Any]],
    contradictions: list[dict[str, Any]],
    evidence_units: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    gaps: list[dict[str, Any]] = []

    for contradiction in contradictions:
        gaps.append(
            {
                "gap": contradiction["tension"],
                "gap_type": "unresolved_contradiction",
                "why_it_matters": "The current notes contain conflicting or uncertain result evidence.",
                "supporting_files": contradiction["supporting_files"],
                "evidence": contradiction["evidence"],
            }
        )

    for pattern in patterns:
        section = pattern.get("section")
        if section == "Limitations":
            gaps.append(
                {
                    "gap": pattern["pattern"],
                    "gap_type": "validation_gap",
                    "why_it_matters": "The same limitation appears across more than one paper note.",
                    "supporting_files": pattern["supporting_files"],
                    "evidence": pattern["evidence"],
                }
            )
        elif section == "Methods":
            gaps.append(
                {
                    "gap": pattern["pattern"],
                    "gap_type": "methodological_gap",
                    "why_it_matters": "The repeated method may indicate a methodological pattern to test against noted results and limitations.",
                    "supporting_files": pattern["supporting_files"],
                    "evidence": pattern["evidence"],
                }
            )

    if gaps:
        return gaps

    limitation_units = [unit for unit in evidence_units if unit["section"] == "Limitations"]
    if limitation_units:
        files = sorted({unit["source_file"] for unit in limitation_units})
        gaps.append(
            {
                "gap": "Limitations are present but not repeated across enough paper notes for a cross-paper gap.",
                "gap_type": "validation_gap",
                "why_it_matters": "The report should avoid unsupported cross-paper claims when evidence is thin.",
                "supporting_files": files,
                "evidence": [unit["text"] for unit in limitation_units[:4]],
            }
        )
    return gaps


def generate_research_ideas(
    gaps: list[dict[str, Any]], evidence_units: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    ideas: list[dict[str, Any]] = []
    for gap in gaps:
        files = gap.get("supporting_files", [])
        if not files:
            continue
        confidence = "medium" if len(files) >= 2 else "low"
        ideas.append(
            {
                "idea": f"Design a follow-up study addressing: {gap['gap']}",
                "derived_from_gap": gap["gap"],
                "possible_study_design": "Use only study designs or methods already present in the supporting notes.",
                "required_data_or_method": "Use data or methods explicitly cited in the evidence snippets.",
                "supporting_files": files,
                "confidence": confidence,
                "evidence": gap.get("evidence", []),
            }
        )
    return ideas


def analyze_obsidian_for_research_gaps(vault_path: str | Path) -> Path:
    parsed_notes = read_obsidian_paper_notes(vault_path)
    concepts = extract_concepts(parsed_notes)
    evidence_units = build_evidence_units(parsed_notes)
    patterns = detect_cross_paper_patterns(evidence_units)
    contradictions = detect_contradictions(evidence_units)
    gaps = detect_research_gaps(patterns, contradictions, evidence_units)
    ideas = generate_research_ideas(gaps, evidence_units)
    validate_phase2_traceability(gaps, ideas)
    report = render_research_gap_report(concepts, patterns, contradictions, gaps, ideas, evidence_units)
    return write_research_gap_report(report, vault_path)
