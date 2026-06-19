import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from research_os_v2.zotero_parser import normalize_zotero_item


class ParserTests(unittest.TestCase):
    def test_normalize_zotero_item_preserves_user_content(self):
        raw = {
            "data": {"title": "Paper", "abstractNote": "Abstract text", "tags": [{"tag": "immune"}]},
            "notes": ["my note"],
            "annotations": [{"annotationText": "raw annotation", "pageLabel": "4", "annotationType": "highlight"}],
        }

        item = normalize_zotero_item(raw)

        self.assertEqual(item["title"], "Paper")
        self.assertEqual(item["abstract"], "Abstract text")
        self.assertEqual(item["notes"], ["my note"])
        self.assertEqual(item["annotations"][0]["text"], "raw annotation")
        self.assertEqual(item["annotations"][0]["page"], "4")
        self.assertEqual(item["annotations"][0]["type"], "highlight")
        self.assertEqual(item["tags"], ["immune"])


if __name__ == "__main__":
    unittest.main()
