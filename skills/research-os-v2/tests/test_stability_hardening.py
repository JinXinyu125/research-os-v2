import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from research_os_v2 import analyze_obsidian_for_research_gaps, export_zotero_to_obsidian
from research_os_v2.classifier import classify_section
from research_os_v2.renderer import render_paper_markdown
from research_os_v2.skill import build_section_map
from research_os_v2.validator import (
    phase1_allowed_texts,
    validate_output,
    validate_phase2_traceability,
)


class StabilityHardeningTests(unittest.TestCase):
    def setUp(self):
        self.item = {
            "title": "Stable Paper",
            "abstract": "Original abstract only.",
            "notes": [
                "Method: regression model in cohort",
                "Results showed Biomarker X increased",
                "Limitation: small sample",
                "Maybe future hypothesis for Biomarker X",
                "My own exact takeaway",
            ],
            "annotations": [
                {"text": "Exact highlighted annotation text.", "page": 7, "type": "highlight"}
            ],
            "tags": ["Biomarker X"],
        }

    def test_annotation_is_never_modified(self):
        markdown = render_paper_markdown(build_section_map(self.item))

        self.assertIn("- [p. 7 | highlight] Exact highlighted annotation text.", markdown)
        self.assertIn("Exact highlighted annotation text.", markdown)
        validate_output(
            markdown,
            source_texts=phase1_allowed_texts(self.item),
            annotations=self.item["annotations"],
        )

    def test_validate_output_rejects_summary_or_new_text(self):
        markdown = render_paper_markdown(build_section_map(self.item))
        unsafe = markdown.replace(
            "- My own exact takeaway",
            "- Summary: this paper means something new",
        )

        with self.assertRaises(ValueError):
            validate_output(unsafe, source_texts=phase1_allowed_texts(self.item))

    def test_classification_is_deterministic_and_single_section(self):
        text = "Future limitation: maybe small sample gap"
        results = [classify_section(text) for _ in range(10)]

        self.assertEqual(results, ["research_ideas"] * 10)
        self.assertIsInstance(results[0], str)

    def test_phase2_traceability_rejects_ideas_without_sources(self):
        with self.assertRaises(ValueError):
            validate_phase2_traceability(
                gaps=[
                    {
                        "gap": "Supported gap",
                        "supporting_files": ["paper-one.md"],
                    }
                ],
                ideas=[{"idea": "Unsupported idea"}],
            )

    def test_repeated_runs_produce_identical_results(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            vault = Path(tmpdir)
            paths_first = export_zotero_to_obsidian([self.item], vault)
            first_markdown = paths_first[0].read_text(encoding="utf-8")
            report_first = analyze_obsidian_for_research_gaps(vault).read_text(encoding="utf-8")

            paths_second = export_zotero_to_obsidian([self.item], vault)
            second_markdown = paths_second[0].read_text(encoding="utf-8")
            report_second = analyze_obsidian_for_research_gaps(vault).read_text(encoding="utf-8")

        self.assertEqual(first_markdown, second_markdown)
        self.assertEqual(report_first, report_second)
        self.assertEqual([path.name for path in paths_first], [path.name for path in paths_second])

    def test_phase2_report_references_source_files(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            vault = Path(tmpdir)
            second_item = {
                **self.item,
                "title": "Stable Paper Two",
                "notes": [
                    "Method: regression model in cohort",
                    "Results showed Biomarker X not significant",
                    "Limitation: small sample",
                ],
            }
            export_zotero_to_obsidian([self.item, second_item], vault)
            report = analyze_obsidian_for_research_gaps(vault).read_text(encoding="utf-8")

        self.assertIn("Stable Paper.md", report)
        self.assertIn("Stable Paper Two.md", report)
        self.assertIn("Sources:", report)


if __name__ == "__main__":
    unittest.main()
