import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from research_os_v2.renderer import render_research_gap_report
from research_os_v2.research_reasoning import (
    build_evidence_units,
    parse_paper_note,
)


NOTE = """# Paper One

## Abstract

Original abstract

## Methods

* Regression model in cohort

## Results

* Biomarker X was significantly increased

## Limitations

* Limitation: small sample

## Key Insights (User Notes Only)

* My takeaway about Biomarker X

## Annotations

* [p. 2 | highlight] Biomarker X annotation

## Research Ideas (User Provided Only)

* Future hypothesis for Biomarker X

## Tags

* Biomarker X
"""


class ResearchReasoningTests(unittest.TestCase):
    def test_parse_paper_note_and_build_evidence_units(self):
        note = parse_paper_note(NOTE, "paper-one.md")
        evidence = build_evidence_units([note])

        self.assertEqual(note["title"], "Paper One")
        self.assertEqual(note["methods"], ["Regression model in cohort"])
        self.assertTrue(any(unit["source_file"] == "paper-one.md" for unit in evidence))
        self.assertTrue(any(unit["section"] == "Methods" for unit in evidence))
        self.assertTrue(any("Biomarker X" in unit["text"] for unit in evidence))

    def test_render_research_gap_report_cites_source_filenames(self):
        report = render_research_gap_report(
            concepts=[
                {
                    "concept": "Biomarker X",
                    "source_files": ["paper-one.md"],
                    "supporting_text": ["Biomarker X was significantly increased"],
                }
            ],
            patterns=[],
            contradictions=[],
            gaps=[
                {
                    "gap": "Repeated limitation around small sample.",
                    "gap_type": "validation_gap",
                    "why_it_matters": "Evidence is limited.",
                    "supporting_files": ["paper-one.md"],
                    "evidence": ["Limitation: small sample"],
                }
            ],
            ideas=[
                {
                    "idea": "Design a follow-up validation study.",
                    "supporting_files": ["paper-one.md"],
                    "evidence": ["Limitation: small sample"],
                }
            ],
            evidence_units=[
                {
                    "source_file": "paper-one.md",
                    "source_files": ["paper-one.md"],
                    "section": "Limitations",
                    "text": "Limitation: small sample",
                }
            ],
        )

        self.assertIn("# Research Gap Report", report)
        self.assertIn("## 9. Evidence Index", report)
        self.assertIn("paper-one.md", report)


if __name__ == "__main__":
    unittest.main()
