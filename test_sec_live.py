import os

from app.tools.sec_edgar_tool import SECEdgarTool
from app.provenance.evidence_extractor import EvidenceExtractor
from app.tools.sec_filing_analyzer import SECFilingAnalyzer


def main():

    print("=" * 60)
    print("LIVE SEC FILING CONTENT TEST")
    print("=" * 60)

    user_agent = os.getenv("SEC_USER_AGENT", "").strip()

    if not user_agent:
        print(
            "SEC_USER_AGENT is missing. "
            "Set it to a descriptive name and your contact email."
        )
        return

    ticker = input(
        "\nEnter Stock Symbol: "
    ).strip().upper()

    if not ticker:
        print("Ticker is required.")
        return

    sec_tool = SECEdgarTool()
    extractor = EvidenceExtractor()

    analyzer = SECFilingAnalyzer(
        user_agent=user_agent
    )

    print("\nRetrieving filing metadata...")

    filings = sec_tool.get_company_filings(
        ticker,
        limit=10
    )

    evidence = extractor.extract(filings)

    sec_links = [
        item
        for item in evidence
        if item["source_type"] == "sec_document_link"
    ]

    print("SEC document links found:", len(sec_links))

    if not sec_links:
        print("No SEC document URLs available.")
        return

    selected = sec_links[0]

    url = selected["url"]

    print("\nFetching SEC filing document...")
    print("Source:", url)

    try:

        result = analyzer.analyze_filing(url)

    except Exception as error:

        print("\nLIVE SEC RETRIEVAL FAILED")
        print("Error:", error)
        return

    print("\n" + "=" * 60)
    print("SEC FILING EXTRACTION RESULTS")
    print("=" * 60)

    print("Source URL:", result["source_url"])
    print("Text Length:", result["text_length"])
    print("Status:", result["status"])

    print(
        "Risk Factors Found:",
        result["risk_factors"]["found"]
    )

    print(
        "MD&A Found:",
        result["management_discussion"]["found"]
    )

    print("\nDOCUMENT PREVIEW:")
    print(result["text_preview"])

    if result["risk_factors"]["found"]:

        print("\nRISK FACTORS CANDIDATE EXCERPT:")
        print(
            result["risk_factors"]["excerpt"][:1500]
        )

    if result["management_discussion"]["found"]:

        print("\nMD&A CANDIDATE EXCERPT:")
        print(
            result["management_discussion"]["excerpt"][:1500]
        )

    print("\nLIVE SEC TEST COMPLETED")


if __name__ == "__main__":
    main()