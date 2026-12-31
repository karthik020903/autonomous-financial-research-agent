from app.graph.research_graph import ResearchGraph


def main():

    print("=" * 60)
    print("LANGGRAPH SOURCE PROVENANCE INTEGRATION TEST")
    print("=" * 60)

    ticker = input("\nEnter Stock Symbol: ").strip().upper()

    query = input("Enter Research Question: ").strip()

    if not ticker or not query:
        print("Ticker and research question are required.")
        return

    try:

        agent = ResearchGraph(
            ticker=ticker,
            max_steps=6
        )

        result = agent.run(query)

        print("\n" + "=" * 60)
        print("FINAL RESEARCH REPORT")
        print("=" * 60)

        print(result["final_report"])

        print("\n" + "=" * 60)
        print("SOURCE PROVENANCE RESULTS")
        print("=" * 60)

        source_records = result["source_provenance"]

        for name, record in source_records.items():

            print(f"\nTool: {name}")
            print("Provider:", record["provider"])
            print("Source URL:", record["source_url"])
            print("Collected At:", record["collected_at"])
            print("Published At:", record["published_at"])
            print("Reporting Period:", record["reporting_period"])
            print("Status:", record["provenance_status"])
            print("Warnings:", record["warnings"])

        print("\n" + "=" * 60)
        print("FINANCIAL VALIDATION RESULTS")
        print("=" * 60)

        print("Validation Status:", result["validation_status"])

        print("Validation Warnings:", result["validation_warnings"])

        print("\n" + "=" * 60)
        print("WORKFLOW RESULTS")
        print("=" * 60)

        print("Ticker:", result["ticker"])
        print("Status:", result["status"])
        print("Tools Executed:", result["step_count"])
        print("Sources Tracked:", len(source_records))

        print("Semantic Report ID:", result["semantic_report_id"])
        print("Episode ID:", result["episode_id"])

        assert result["status"] == "completed"
        assert result["final_report"].strip()
        assert result["semantic_report_id"]
        assert result["episode_id"]

        assert len(source_records) == result["step_count"]

        for record in source_records.values():
            assert record["collected_at"]
            assert record["tool_name"]
            assert record["ticker"] == ticker

        print("\nALL SOURCE TRACKING CHECKS PASSED!")

    except Exception as error:

        print("\nSOURCE TRACKING INTEGRATION FAILED!")
        print("Error:", error)
        raise


if __name__ == "__main__":
    main()