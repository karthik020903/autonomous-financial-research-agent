import os

from app.tools.tool_registry import ToolRegistry


def main():

    print("=" * 60)
    print("LIVE SEC CONTENT REGISTRY TEST")
    print("=" * 60)

    if not os.getenv("SEC_USER_AGENT", "").strip():
        print("ERROR: SEC_USER_AGENT is not configured")
        return

    ticker = input(
        "\nEnter Stock Symbol: "
    ).strip().upper()

    if not ticker:
        print("Ticker is required")
        return

    registry = ToolRegistry(ticker)

    result = registry.execute_tool(
        "sec_filing_content"
    )

    print("\nTool Status:", result["status"])

    if result["status"] == "error":

        print("Error:", result.get("error"))
        return

    data = result["result"]

    print("\nFiling Type:", data["filing_type"])
    print("Source URL:", data["source_url"])
    print("Retrieved At:", data["retrieved_at"])
    print("Text Length:", data["text_length"])

    print(
        "Risk Factors Found:",
        data["risk_factors"]["found"]
    )

    print(
        "MD&A Found:",
        data["management_discussion"]["found"]
    )

    print("\nRisk Factors Candidate:")
    print(
        data["risk_factors"]["excerpt"][:1000]
    )

    print("\nMD&A Candidate:")
    print(
        data["management_discussion"]["excerpt"][:1000]
    )

    assert data["status"] == "content_retrieved"
    assert data["source_url"]
    assert data["extraction_verified"] is False

    print("\nLIVE SEC REGISTRY TEST COMPLETED!")


if __name__ == "__main__":
    main()