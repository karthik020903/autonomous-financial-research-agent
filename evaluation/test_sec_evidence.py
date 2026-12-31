import unittest

from app.multi_agent.evidence_agent import EvidenceVerificationAgent


class SECEvidenceEvaluationTests(unittest.TestCase):

    def setUp(self):
        self.agent = EvidenceVerificationAgent()

        self.sec_url = (
            "https://www.sec.gov/Archives/edgar/data/"
            "320193/000032019326000001/example.htm"
        )

        self.valid_sec = {
            "status": "success",
            "result": {
                "status": "content_retrieved",
                "source_url": self.sec_url,
                "extraction_verified": True,
            },
        }

    def inspect_sec(self, response):
        return self.agent.inspect({"sec": response})

    def test_valid_sec_response(self):
        result = self.inspect_sec(self.valid_sec)

        self.assertEqual(
            result["successful_agents"],
            1
        )

        self.assertEqual(
            result["sources_found"],
            1
        )

    def test_sec_source_url_preserved(self):
        result = self.inspect_sec(self.valid_sec)

        # Verify the evidence inspection detects the source.
        self.assertEqual(result["sources_found"], 1)

        # Verify the original response retains its URL.
        self.assertEqual(
            self.valid_sec["result"]["source_url"],
            self.sec_url
        )

    def test_missing_sec_source(self):
        response = {
            "status": "success",
            "result": {
                "status": "content_retrieved",
                "extraction_verified": True,
            },
        }

        result = self.inspect_sec(response)

        self.assertEqual(
            result["sources_found"],
            0
        )

        self.assertIn(
            "sec: no source URLs found",
            result["warnings"]
        )

    def test_unverified_sec_extraction(self):
        response = {
            "status": "success",
            "result": {
                "status": "content_retrieved",
                "source_url": self.sec_url,
                "extraction_verified": False,
            },
        }

        result = self.inspect_sec(response)

        self.assertIn(
            "SEC section extraction is not independently verified",
            result["warnings"]
        )

    def test_verified_sec_extraction(self):
        result = self.inspect_sec(self.valid_sec)

        self.assertNotIn(
            "SEC section extraction is not independently verified",
            result["warnings"]
        )

    def test_failed_sec_agent(self):
        response = {
            "status": "error",
            "error": "SEC service unavailable",
        }

        result = self.inspect_sec(response)

        self.assertEqual(
            result["successful_agents"],
            0
        )

        self.assertEqual(
            result["status"],
            "failed"
        )

    def test_invalid_sec_response(self):
        result = self.inspect_sec(None)

        self.assertEqual(
            result["status"],
            "failed"
        )

        self.assertIn(
            "sec: invalid tool response",
            result["warnings"]
        )

    def test_sec_and_financial_sources(self):
        financial = {
            "status": "success",
            "result": {
                "status": "matched",
                "cross_source_verified": True,
                "matched_count": 5,
                "conflict_count": 0,
                "source_url": "https://finance.yahoo.com/example",
            },
        }

        result = self.agent.inspect({
            "sec": self.valid_sec,
            "financial": financial,
        })

        self.assertEqual(
            result["successful_agents"],
            2
        )

        self.assertEqual(
            result["sources_found"],
            2
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)