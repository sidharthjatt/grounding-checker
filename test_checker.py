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
        self.assertEqual(self.verdict_for_case("supported.txt"), ["supported", "supported"])

    def test_unsupported_case(self):
        self.assertEqual(self.verdict_for_case("unsupported.txt"), ["unsupported", "unsupported"])

    def test_partial_case(self):
        self.assertEqual(self.verdict_for_case("partial.txt"), ["supported", "unsupported"])

    def test_contradicted_case(self):
        self.assertEqual(self.verdict_for_case("contradicted.txt"), ["contradicted", "contradicted"])

    def test_off_topic_case(self):
        self.assertEqual(self.verdict_for_case("off_topic.txt"), ["unsupported"])

    def test_unrelated_number_is_unsupported_without_overlap(self):
        result = check_claim("Our store opens at 9 every morning.", POLICY)
        self.assertEqual(result["verdict"], "unsupported")
        self.assertEqual(result["coverage"], 0.0)

    def test_number_mismatch_is_contradicted(self):
        result = check_claim("Refunds are available within 30 days of purchase.", POLICY)
        self.assertEqual(result["verdict"], "contradicted")

    def test_number_word_mismatch_is_contradicted(self):
        result = check_claim("Refunds are available within thirty days of delivery.", POLICY)
        self.assertEqual(result["verdict"], "contradicted")

    def test_matching_claim_number_ignores_extra_evidence_number(self):
        result = check_claim(
            "Refunds are available within 14 days.",
            "Refunds are available within 14 days for up to 2 items.",
        )
        self.assertEqual(result["verdict"], "supported")

    def test_claim_number_absent_from_evidence_cannot_be_supported(self):
        result = check_claim("Contact support within 3 days to request a refund.", "Contact support to request a refund.")
        self.assertEqual(result["verdict"], "partial")

    def test_negation_flip_is_contradicted(self):
        result = check_claim("Refunds are not available within 14 days of purchase.", POLICY)
        self.assertEqual(result["verdict"], "contradicted")

    @unittest.expectedFailure
    def test_paraphrase_money_back_matches_refund(self):
        result = check_claim("Money back is available within 14 days of purchase.", POLICY)
        self.assertEqual(result["verdict"], "supported")


if __name__ == "__main__":
    unittest.main()
