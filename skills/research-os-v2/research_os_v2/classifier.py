"""Deterministic text classification for Zotero notes."""

from __future__ import annotations

SECTION_METHODS = "methods"
SECTION_RESULTS = "results"
SECTION_LIMITATIONS = "limitations"
SECTION_KEY_INSIGHTS = "key_insights"
SECTION_RESEARCH_IDEAS = "research_ideas"

METHOD_KEYWORDS = (
    "method",
    "methodology",
    "model",
    "regression",
    "cohort",
    "trial",
    "study design",
    "design",
    "analysis",
    "statistical",
    "sample",
    "inclusion",
    "exclusion",
    "dataset",
    "sequencing",
    "single-cell",
    "scrna",
    "bulk rna",
    "validation",
)

RESULT_KEYWORDS = (
    "result",
    "found",
    "showed",
    "significant",
    "increased",
    "decreased",
    "associated",
    "correlated",
    "difference",
    "higher",
    "lower",
    "improved",
    "reduced",
    "enriched",
    "upregulated",
    "downregulated",
)

LIMITATION_KEYWORDS = (
    "limitation",
    "bias",
    "small sample",
    "sample size",
    "constraint",
    "weakness",
    "retrospective",
    "single-center",
    "confounding",
    "lack of validation",
    "insufficient",
    "unclear",
    "not clear",
)

IDEA_KEYWORDS = (
    "idea",
    "hypothesis",
    "future",
    "could study",
    "possible project",
    "research question",
    "gap",
    "maybe",
    "can explore",
    "worth testing",
)


def _contains_keyword(text: str, keywords: tuple[str, ...]) -> bool:
    lowered = text.casefold()
    return any(keyword in lowered for keyword in keywords)


def classify_section(text: str) -> str:
    """Classify text using the required deterministic priority order."""
    if _contains_keyword(text, IDEA_KEYWORDS):
        return SECTION_RESEARCH_IDEAS
    if _contains_keyword(text, LIMITATION_KEYWORDS):
        return SECTION_LIMITATIONS
    if _contains_keyword(text, METHOD_KEYWORDS):
        return SECTION_METHODS
    if _contains_keyword(text, RESULT_KEYWORDS):
        return SECTION_RESULTS
    return SECTION_KEY_INSIGHTS
