import unittest
from pathlib import Path

from checker import check_answer, check_claim


ROOT = Path(__file__).parent
POLICY = (ROOT / "cases" / "policy.txt").read_text(encoding="utf-8")


class CheckerTests(unittest.TestCase):
    def verdict_for_case(self, filename):
        answer = (ROOT / "cases" / filename).read_text(encoding="utf-8")
        return [result["verdict"] for result in check_answer(POLICY, answer)]

    def test_supported_case(self):
        self.assertEqual(self.verdict_for_case("supported.txt"), ["supported"])

    def test_unsupported_case(self):
        self.assertEqual(self.verdict_for_case("unsupported.txt"), ["unsupported"])

    def test_partial_case(self):
        self.assertEqual(self.verdict_for_case("partial.txt"), ["partial"])

    def test_number_mismatch_is_contradicted(self):
        result = check_claim("Refunds are available within 30 days of purchase.", POLICY)
        self.assertEqual(result["verdict"], "contradicted")

    def test_negation_flip_is_contradicted(self):
        result = check_claim("Refunds are not available within 14 days of purchase.", POLICY)
        self.assertEqual(result["verdict"], "contradicted")

    @unittest.expectedFailure
    def test_paraphrase_money_back_matches_refund(self):
        result = check_claim("Money back is available within 14 days of purchase.", POLICY)
        self.assertEqual(result["verdict"], "supported")


if __name__ == "__main__":
    unittest.main()
