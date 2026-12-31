from app.tools.financial_crosscheck_tool import (
    FinancialCrosscheckTool
)


class FakeSECTool:

    def get_financial_metrics(
        self,
        period_start,
        period_end,
        form
    ):

        return {
            "metrics": [
                {
                    "metric": "NetIncomeLoss",
                    "value": "1000000",
                    "unit": "USD",
                    "period_start": period_start,
                    "period_end": period_end,
                    "source": "SEC EDGAR XBRL",
                    "source_url": "https://data.sec.gov/example"
                }
            ]
        }


class FakeRegistry:

    def __init__(self, value="1000000"):
        self.value = value

    def execute_tool(self, name):

        assert name == "financial_metrics"

        return {
            "status": "success",
            "result": {
                "metrics": [
                    {
                        "metric": "net_income",
                        "value": self.value,
                        "unit": "USD",
                        "period_start": "2025-07-01",
                        "period_end": "2026-06-30",
                        "source": "Independent Test Provider",
                        "source_url": (
                            "https://example.org/financials"
                        )
                    }
                ]
            }
        }


def main():

    print("=" * 60)
    print("FINANCIAL CROSSCHECK INTEGRATION TEST")
    print("=" * 60)

    print("\nTEST 1: MATCHING FIGURES")

    tool = FinancialCrosscheckTool(
        ticker="MSFT",
        registry=FakeRegistry(),
        sec_tool=FakeSECTool()
    )

    result = tool.analyze()

    assert result["matched_count"] == 1
    assert result["cross_source_verified"] is True

    print("Matching figures: PASSED")

    print("\nTEST 2: CONFLICT DETECTION")

    tool = FinancialCrosscheckTool(
        ticker="MSFT",
        registry=FakeRegistry("1500000"),
        sec_tool=FakeSECTool()
    )

    result = tool.analyze()

    assert result["conflict_count"] == 1

    assert result["status"] == "conflicts_detected"

    print("Conflict detection: PASSED")

    print("\nTEST 3: MISSING COMPARISON DATA")

    tool = FinancialCrosscheckTool(
        ticker="MSFT",
        registry=None,
        sec_tool=FakeSECTool()
    )

    result = tool.analyze()

    assert result["status"] == "insufficient_evidence"

    assert result["cross_source_verified"] is False

    print("Missing evidence handling: PASSED")

    print("\n" + "=" * 60)
    print("ALL FINANCIAL CROSSCHECK TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    main()