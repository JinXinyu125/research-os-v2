import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from research_os_v2.obsidian_io import sanitize_filename
from research_os_v2.renderer import render_paper_markdown
from research_os_v2.skill import build_section_map


class RendererTests(unittest.TestCase):
    def test_sanitize_filename(self):
        self.assertEqual(sanitize_filename('A:B/C*D?'), "A_B_C_D_.md")

    def test_render_paper_markdown_uses_strict_sections_and_preserves_annotations(self):
        item = {
            "title": "Paper A",
            "abstract": "Original abstract.",
            "notes": [
                "Method: regression model",
                "Results showed increased signal",
                "Limitation: small sample",
                "Maybe future hypothesis",
                "My own takeaway",
            ],
            "annotations": [{"text": "Raw highlighted text", "page": 3, "type": "highlight"}],
            "tags": ["tag1"],
        }

        markdown = render_paper_markdown(build_section_map(item))

        self.assertIn("# Paper A", markdown)
        self.assertIn("## Methods", markdown)
        self.assertIn("- Method: regression model", markdown)
        self.assertIn("- Results showed increased signal", markdown)
        self.assertIn("- Limitation: small sample", markdown)
        self.assertIn("- Maybe future hypothesis", markdown)
        self.assertIn("- My own takeaway", markdown)
        self.assertIn("- [p. 3 | highlight] Raw highlighted text", markdown)
        self.assertNotIn("AI-generated", markdown)


if __name__ == "__main__":
    unittest.main()
