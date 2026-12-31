import json
import os
import unittest

from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from app.multi_agent.multi_agent_graph import (
    MultiAgentResearchGraph
)

from app.multi_agent.gemini_adapter import (
    GeminiAdapter
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")


COMPANIES = {
    "MSFT": "Microsoft",
    "AAPL": "Apple",
    "NVDA": "NVIDIA",
}


class MultiCompanyIntegrationTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        if os.getenv("RUN_LIVE_INTEGRATION") != "1":
            raise unittest.SkipTest(
                "Live integration disabled. "
                "Set RUN_LIVE_INTEGRATION=1 to execute."
            )

        cls.results = []

    @classmethod
    def tearDownClass(cls):

        if not hasattr(cls, "results"):
            return

        output_path = (
            PROJECT_ROOT
            / "evaluation"
            / "multi_company_results.json"
        )

        output_path.write_text(
            json.dumps(
                cls.results,
                indent=2,
                default=str
            ),
            encoding="utf-8"
        )

    def test_multiple_companies(self):

        for ticker, company_name in COMPANIES.items():

            with self.subTest(ticker=ticker):

                agent = None

                record = {
                    "ticker": ticker,
                    "company": company_name,
                    "timestamp": datetime.now(
                        timezone.utc
                    ).isoformat(),
                    "status": "unknown",
                }

                try:

                    gemini_client = GeminiAdapter()

                    agent = MultiAgentResearchGraph(
                        ticker=ticker,
                        gemini_client=gemini_client
                    )

                    query = (
                        f"Analyze {company_name}'s financial "
                        "performance, SEC filing risks, "
                        "and recent market developments."
                    )

                    result = agent.run(query)

                    financial = result.get(
                        "financial_result", {}
                    ).get("result", {})

                    evidence = result.get(
                        "evidence_result", {}
                    )

                    report = result.get(
                        "final_report", ""
                    )

                    record.update({
                        "status": result.get(
                            "status", "unknown"
                        ),
                        "financial_status": financial.get(
                            "status"
                        ),
                        "matched_count": financial.get(
                            "matched_count", 0
                        ),
                        "conflict_count": financial.get(
                            "conflict_count", 0
                        ),
                        "sources_found": evidence.get(
                            "sources_found", 0
                        ),
                        "report_length": len(
                            report or ""
                        ),
                        "thread_id": result.get(
                            "thread_id"
                        ),
                    })

                    self.assertIsInstance(
                        result,
                        dict
                    )

                    self.assertTrue(
                        report,
                        "Research report is empty"
                    )

                    self.assertGreater(
                        len(report),
                        100,
                        "Research report is unexpectedly short"
                    )

                    self.assertGreater(
                        evidence.get(
                            "sources_found", 0
                        ),
                        0,
                        "No evidence sources found"
                    )

                    self.assertIn(
                        financial.get("status"),
                        {
                            "matched",
                            "conflicts_detected",
                            "partially_verified",
                            "insufficient_evidence",
                        },
                        "Unexpected financial verification status"
                    )

                    record["integration_passed"] = True

                except Exception as error:

                    record["integration_passed"] = False
                    record["error"] = str(error)

                    raise

                finally:

                    self.results.append(record)

                    if agent is not None:
                        agent.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)