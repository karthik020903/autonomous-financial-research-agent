import unittest

from unittest.mock import MagicMock

from app.multi_agent.evidence_agent import (
    EvidenceVerificationAgent
)


class MultiAgentReliabilityTests(unittest.TestCase):

    def setUp(self):

        self.evidence_agent = EvidenceVerificationAgent()

        self.financial_result = {
            "status": "success",
            "result": {
                "status": "matched",
                "cross_source_verified": True,
                "matched_count": 5,
                "conflict_count": 0,
                "source_url": (
                    "https://data.sec.gov/example"
                )
            }
        }

        self.sec_result = {
            "status": "success",
            "result": {
                "status": "content_retrieved",
                "source_url": (
                    "https://www.sec.gov/example"
                ),
                "extraction_verified": False
            }
        }

        self.news_result = {
            "status": "success",
            "result": [
                {
                    "title": "Sample financial news",
                    "url": "https://example.com/news"
                }
            ]
        }

    def test_all_agents_successful(self):

        result = self.evidence_agent.inspect({
            "financial": self.financial_result,
            "sec": self.sec_result,
            "news": self.news_result
        })

        self.assertEqual(
            result["successful_agents"],
            3
        )

        self.assertEqual(
            result["sources_found"],
            3
        )

    def test_financial_agent_failure(self):

        failed_financial = {
            "status": "error",
            "error": "Financial API unavailable"
        }

        result = self.evidence_agent.inspect({
            "financial": failed_financial,
            "sec": self.sec_result,
            "news": self.news_result
        })

        self.assertEqual(
            result["successful_agents"],
            2
        )

        self.assertEqual(
            result["status"],
            "partial"
        )

    def test_sec_extraction_warning(self):

        result = self.evidence_agent.inspect({
            "sec": self.sec_result
        })

        self.assertIn(
            "SEC section extraction is not independently verified",
            result["warnings"]
        )

    def test_financial_conflict_detection(self):

        conflicting_financial = {
            "status": "success",
            "result": {
                "conflict_count": 2,
                "cross_source_verified": False,
                "source_url": (
                    "https://data.sec.gov/example"
                )
            }
        }

        result = self.evidence_agent.inspect({
            "financial": conflicting_financial
        })

        self.assertIn(
            "Financial discrepancies detected",
            result["warnings"]
        )

    def test_missing_news_source(self):

        missing_news = {
            "status": "success",
            "result": [
                {
                    "title": "News without URL"
                }
            ]
        }

        result = self.evidence_agent.inspect({
            "news": missing_news
        })

        self.assertIn(
            "news: no source URLs found",
            result["warnings"]
        )

    def test_all_agents_failed(self):

        failed = {
            "status": "error",
            "error": "Service unavailable"
        }

        result = self.evidence_agent.inspect({
            "financial": failed,
            "sec": failed,
            "news": failed
        })

        self.assertEqual(
            result["successful_agents"],
            0
        )

        self.assertEqual(
            result["status"],
            "failed"
        )

    def test_invalid_agent_response(self):

        result = self.evidence_agent.inspect({
            "financial": None
        })

        self.assertEqual(
            result["status"],
            "failed"
        )

        self.assertIn(
            "financial: invalid tool response",
            result["warnings"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)