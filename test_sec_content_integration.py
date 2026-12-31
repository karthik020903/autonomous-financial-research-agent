from app.tools.sec_content_tool import SECContentTool
from app.tools.tool_registry import ToolRegistry


class FakeSECTool:

    def get_company_filings(self, ticker, limit=10):

        return {
            "filings": [
                {
                    "form": "8-K",
                    "filing_url": (
                        "https://www.sec.gov/Archives/"
                        "edgar/data/123/example8k.htm"
                    )
                },
                {
                    "form": "10-K",
                    "filing_url": (
                        "https://www.sec.gov/Archives/"
                        "edgar/data/123/example10k.htm"
                    )
                }
            ]
        }


class FakeAnalyzer:

    def analyze_filing(self, url):

        assert url.endswith("example10k.htm")

        return {
            "retrieved_at": "2026-01-01T00:00:00+00:00",
            "text_length": 5000,
            "risk_factors": {
                "found": True,
                "excerpt": "Sample risk factor text",
                "verified_section": False
            },
            "management_discussion": {
                "found": True,
                "excerpt": "Sample management discussion",
                "verified_section": False
            },
            "content_analyzed": True
        }


def main():

    print("=" * 60)
    print("SEC CONTENT TOOL INTEGRATION TEST")
    print("=" * 60)

    tool = SECContentTool(
        ticker="MSFT",
        sec_tool=FakeSECTool(),
        analyzer=FakeAnalyzer()
    )

    print("\nTEST 1: FILING SELECTION")

    result = tool.analyze()

    assert result["filing_type"] == "10-K"

    print("Preferred filing selection: PASSED")

    print("\nTEST 2: CONTENT EXTRACTION")

    assert result["status"] == "content_retrieved"

    assert result["risk_factors"]["found"] is True

    assert result["management_discussion"]["found"] is True

    print("Filing content extraction: PASSED")

    print("\nTEST 3: VERIFICATION STATUS")

    assert result["extraction_verified"] is False

    assert (
        result["risk_factors"]["verified_section"]
        is False
    )

    print("Verification status: PASSED")

    print("\nTEST 4: TOOL REGISTRY")

    registry = ToolRegistry("MSFT")

    registered_names = {
        item["name"]
        for item in registry.list_tools()
    }

    assert "sec_filing_content" in registered_names

    print("SEC content tool registration: PASSED")

    print("\nTEST 5: REGISTRY EXECUTION")

    registry.register_tool(
        name="sec_content_test",
        function=tool.analyze,
        description="Offline SEC content test"
    )

    execution = registry.execute_tool(
        "sec_content_test"
    )

    assert execution["status"] == "success"

    assert (
        execution["result"]["status"]
        == "content_retrieved"
    )

    print("Tool Registry execution: PASSED")

    print("\n" + "=" * 60)
    print("ALL SEC CONTENT INTEGRATION TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    main()