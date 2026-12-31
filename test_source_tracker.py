from pprint import pprint

from app.tools.financial_tool import FinancialTool
from app.provenance.source_tracker import SourceTracker


def main():

    print("=" * 60)
    print("SOURCE TRACKING TEST")
    print("=" * 60)

    ticker = input(
        "\nEnter Stock Symbol: "
    ).strip().upper()

    if not ticker:
        print("Stock symbol is required.")
        return

    try:

        financial_tool = FinancialTool(ticker)

        tracker = SourceTracker(ticker)

        print("\nTEST 1: RETRIEVE FINANCIAL DATA")

        financial_data = (
            financial_tool.get_financial_metrics()
        )

        pprint(financial_data)

        print("\nTEST 2: TRACK SOURCE METADATA")

        result = tracker.track(
            tool_name="financial_metrics",
            data=financial_data,
            provider=None,
            source_url=None,
            reporting_period=None
        )

        pprint(result)

        assert result["ticker"] == ticker
        assert result["tool_name"] == "financial_metrics"
        assert result["collected_at"]
        assert result["provenance_status"] == "incomplete"

        print("\nSource metadata tracking: PASSED")

        print("\nTEST 3: VERIFY MISSING METADATA")

        expected_warnings = [
            "Original data provider is not identified",
            "Direct source URL is unavailable",
            "Financial reporting period is unavailable"
        ]

        for warning in expected_warnings:
            assert warning in result["warnings"]

        print("Missing metadata detection: PASSED")

        print("\nTEST 4: INVALID SOURCE URL")

        try:

            tracker.track(
                tool_name="financial_metrics",
                data=financial_data,
                source_url="invalid-url"
            )

        except ValueError:

            print("Invalid URL handling: PASSED")

        else:

            raise AssertionError(
                "Invalid source URL was accepted"
            )

        print("\n" + "=" * 60)
        print("SOURCE TRACKING TEST COMPLETED")
        print("=" * 60)

    except Exception as error:

        print("\nSOURCE TRACKING TEST FAILED!")
        print("Error:", error)
        raise


if __name__ == "__main__":
    main()