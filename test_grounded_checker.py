import unittest
from pathlib import Path

from grounded_checker import check_answer


ROOT = Path(__file__).parent
REFERENCE = (ROOT / "examples" / "policy.txt").read_text(encoding="utf-8")


class CheckerExamplesTest(unittest.TestCase):
    def verdict_for(self, filename):
        answer = (ROOT / "examples" / filename).read_text(encoding="utf-8")
        results = check_answer(REFERENCE, answer)
        self.assertEqual(len(results), 1)
        return results[0]

    def test_supported_example(self):
        self.assertEqual(self.verdict_for("supported.txt").verdict, "supported")

    def test_unsupported_example(self):
        self.assertEqual(self.verdict_for("unsupported.txt").verdict, "unsupported")

    def test_partial_example(self):
        self.assertEqual(self.verdict_for("partial.txt").verdict, "partial")


if __name__ == "__main__":
    unittest.main()
