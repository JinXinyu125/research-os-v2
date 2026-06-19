---
name: research-os-v2
description: Research OS v2 deterministic Zotero-to-Obsidian research workflow for preserving user PDF notes and annotations, then analyzing those Obsidian paper notes for cross-paper patterns, contradictions, research gaps, and traceable research ideas. Use when working with Zotero exports, Obsidian paper-note vaults, or thesis/paper planning based strictly on the user's existing notes.
---

# Research OS v2

Use this skill when the user wants to:

- Convert Zotero paper metadata, notes, and annotations into structured Obsidian Markdown paper notes.
- Preserve the user's own Zotero annotations and notes without summarizing, rewriting, or inventing content.
- Analyze existing Obsidian paper notes for cross-paper patterns, tensions, research gaps, and research ideas with source-file traceability.

## Core Rules

- Keep Phase 1 deterministic.
- Do not summarize full papers during Phase 1.
- Do not rewrite user notes or annotations during Phase 1.
- Do not generate research ideas during Phase 1.
- During Phase 2, use only content already present in `ObsidianVault/Papers/*.md`.
- Do not use external literature knowledge, network calls, embeddings, vector stores, autonomous agents, planners, databases, or memory graphs.
- Every generated Phase 2 idea must cite at least one source Markdown filename.
- If evidence is insufficient, write: `Insufficient evidence in current Obsidian notes.`
- Validate Phase 1 output with `validate_output(...)` before writing notes. Reject missing sections, generated summary markers, modified annotations, and any content line not present in the input strings.
- Validate Phase 2 gaps and ideas with `validate_phase2_traceability(...)`. Reject any generated gap or idea that lacks source-file traceability.

## Public Python Interface

The bundled Python package is `research_os_v2`.

Use:

```python
from research_os_v2 import (
    export_zotero_to_obsidian,
    analyze_obsidian_for_research_gaps,
)

export_zotero_to_obsidian(items, vault_path)
analyze_obsidian_for_research_gaps(vault_path)
```

## Phase 1

Call `export_zotero_to_obsidian(items, vault_path)` to write one Markdown file per Zotero item into:

```text
ObsidianVault/Papers/{sanitized_title}.md
```

Each paper note uses exactly these sections:

```text
# {title}

## Abstract

## Methods

## Results

## Limitations

## Key Insights (User Notes Only)

## Annotations

## Research Ideas (User Provided Only)

## Tags
```

Classification is rule-based and deterministic, with priority:

1. Research Ideas
2. Limitations
3. Methods
4. Results
5. Key Insights

All raw annotations also appear verbatim in `## Annotations`.

## Phase 2

Call `analyze_obsidian_for_research_gaps(vault_path)` to read:

```text
ObsidianVault/Papers/*.md
```

and write:

```text
ObsidianVault/Research_Output/research_gap_report.md
```

The report uses exactly these sections:

```text
# Research Gap Report

## 1. Concept Map

## 2. Cross-Paper Patterns

## 3. Repeated Methods

## 4. Repeated Findings

## 5. Shared Limitations

## 6. Contradictions or Tensions

## 7. Research Gaps

## 8. Research Ideas

## 9. Evidence Index
```

## Validation

Run the standard-library tests from the repository or copied skill parent:

```powershell
python -m unittest discover -s skills\research-os-v2\tests
```

If `python` is not on PATH, use the active Codex runtime Python.
