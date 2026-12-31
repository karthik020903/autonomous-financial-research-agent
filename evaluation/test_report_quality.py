import unittest

from evaluation.report_quality_evaluator import (
    ReportQualityEvaluator
)


class ReportQualityTests(unittest.TestCase):

    def setUp(self):
        self.evaluator = ReportQualityEvaluator()

        self.report = """
        # Executive Summary
        The company maintained stable operations.

        # Financial Analysis
        Revenue was $100 million.

        # Risk Analysis
        Market competition remains a risk.

        # Sources
        https://www.sec.gov/example
        """

        self.evidence = {
            "expected_values": [100000000]
        }

    def test_complete_report(self):
        result = self.evaluator.evaluate(
            self.report,
            self.evidence
        )

        self.assertEqual(
            result["missing_sections"],
            []
        )

        self.assertEqual(
            result["unsupported_figures"],
            []
        )

        self.assertEqual(result["score"], 100.0)

    def test_missing_sections(self):
        result = self.evaluator.evaluate(
            "# Executive Summary\nBrief overview."
        )

        self.assertIn(
            "financial_analysis",
            result["missing_sections"]
        )

        self.assertIn(
            "risk_analysis",
            result["missing_sections"]
        )

    def test_missing_sources(self):
        report = self.report.replace(
            "https://www.sec.gov/example",
            ""
        )

        result = self.evaluator.evaluate(
            report,
            self.evidence
        )

        self.assertEqual(
            result["source_urls"],
            []
        )

    def test_unsupported_financial_figure(self):
        report = self.report.replace(
            "$100 million",
            "$150 million"
        )

        result = self.evaluator.evaluate(
            report,
            self.evidence
        )

        self.assertIn(
            "$150 million",
            result["unsupported_figures"]
        )

    def test_currency_parsing(self):
        result = self.evaluator.evaluate(
            "Revenue was $2.5 billion."
        )

        self.assertEqual(
            result["financial_figures"][0]["value"],
            2500000000
        )

    def test_contradiction_detection(self):
        report = """
        Revenue increased during the year.
        Revenue decreased during the year.
        """

        result = self.evaluator.evaluate(report)

        self.assertTrue(
            result["contradictions"]
        )

    def test_empty_report(self):
        result = self.evaluator.evaluate("")

        self.assertIn(
            "Report is empty",
            result["warnings"]
        )

    def test_invalid_report_type(self):
        result = self.evaluator.evaluate(None)

        self.assertIn(
            "Report is empty",
            result["warnings"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)