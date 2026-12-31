import unittest
from unittest.mock import MagicMock, patch

from app.tools.financial_crosscheck_tool import (
    FinancialCrosscheckTool
)


class PeriodSafetyTests(unittest.TestCase):

    def test_mismatched_periods_not_matched(self):

        sec_record = {
            "metric": "revenue",
            "value": "100000000",
            "unit": "USD",
            "period_start": "2024-09-29",
            "period_end": "2025-09-27",
            "source": "SEC EDGAR XBRL",
            "source_url": "https://data.sec.gov/example"
        }

        yahoo_record = {
            "metric": "revenue",
            "value": "100000000",
            "unit": "USD",
            "period_start": "2024-09-29",
            "period_end": "2025-09-30",
            "source": "Yahoo Finance",
            "source_url": "https://finance.yahoo.com/example"
        }

        mock_sec = MagicMock()
        mock_sec.get_financial_metrics.return_value = {
            "metrics": [sec_record],
            "source_url": sec_record["source_url"]
        }

        with patch(
            "app.tools.financial_crosscheck_tool.FinancialTool"
        ) as mock_financial:

            mock_financial.return_value.get_annual_financial_records.return_value = {
                "metrics": [yahoo_record]
            }

            tool = FinancialCrosscheckTool(
                ticker="AAPL",
                sec_tool=mock_sec
            )

            result = tool.analyze(
                period_start="2024-09-29",
                period_end="2025-09-27"
            )

        self.assertEqual(
            result["matched_count"],
            0
        )

        self.assertEqual(
            result["unresolved_count"],
            1
        )

        self.assertEqual(
            result["comparisons"][0]["status"],
            "not_comparable"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)