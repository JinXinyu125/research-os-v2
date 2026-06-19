import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from research_os_v2.classifier import classify_section


class ClassifierTests(unittest.TestCase):
    def test_classify_section_priority_and_defaults(self):
        self.assertEqual(classify_section("Future hypothesis: could study this cohort"), "research_ideas")
        self.assertEqual(classify_section("Limitation: small sample size"), "limitations")
        self.assertEqual(classify_section("Method used regression analysis"), "methods")
        self.assertEqual(classify_section("Results showed significant difference"), "results")
        self.assertEqual(classify_section("This feels important to my thesis"), "key_insights")


if __name__ == "__main__":
    unittest.main()
