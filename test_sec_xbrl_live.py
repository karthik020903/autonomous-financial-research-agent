import json

from app.tools.sec_xbrl_tool import SECXBRLTool


def main():

    print("=" * 60)
    print("LIVE SEC XBRL FINANCIAL DATA TEST")
    print("=" * 60)

    tool = SECXBRLTool(
        cik="0000789019"
    )

    result = tool.get_financial_metrics(
        period_start="2025-07-01",
        period_end="2026-06-30",
        form="10-K"
    )

    print("\nCompany:", result["company"])
    print("Provider:", result["provider"])
    print("Period:", result["reporting_period"])
    print("Metrics Found:", result["metrics_found"])

    for metric in result["metrics"]:

        print("\nMetric:", metric["metric"])
        print("Value:", metric["value"])
        print("Unit:", metric["unit"])
        print("Filing Date:", metric["filing_date"])
        print("Accession:", metric["filing_accession"])

    assert result["company"]
    assert result["source_url"]
    assert result["metrics_found"] > 0

    with open(
        "sec_xbrl_result.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            result,
            file,
            indent=4
        )

    print("\nSEC XBRL DATA SAVED SUCCESSFULLY!")
    print("LIVE SEC XBRL TEST COMPLETED!")


if __name__ == "__main__":
    main()