from app.tools.sec_edgar_tool import SECEdgarTool


def main():

    print("=" * 60)
    print("SEC EDGAR INTEGRATION TEST")
    print("=" * 60)

    ticker = input(
        "Enter Stock Symbol: "
    ).strip().upper()

    try:

        tool = SECEdgarTool()

        result = tool.get_company_filings(
            ticker,
            limit=5
        )

        print("\nCOMPANY INFORMATION")

        print(
            "Company:",
            result["company_name"]
        )

        print(
            "Ticker:",
            result["ticker"]
        )

        print(
            "CIK:",
            result["cik"]
        )

        print("\nRECENT SEC FILINGS")

        for filing in result["filings"]:

            print("\n" + "-" * 50)

            print(
                "Form:",
                filing["form"]
            )

            print(
                "Date:",
                filing["filing_date"]
            )

            print(
                "URL:",
                filing["filing_url"]
            )

        if not result["filings"]:
            print("No matching recent filings found.")

        print("\nSEC EDGAR TEST COMPLETED!")

    except Exception as error:

        print("\nSEC EDGAR TEST FAILED")

        print("Error:", error)


if __name__ == "__main__":
    main()