from app.graph.research_graph import ResearchGraph


def main():

    print("=" * 60)
    print("LANGGRAPH AUTONOMOUS FINANCIAL RESEARCH AGENT")
    print("=" * 60)

    ticker = input(
        "\nEnter Stock Symbol: "
    ).strip().upper()

    query = input(
        "Enter Research Question: "
    ).strip()

    if not ticker or not query:
        print("Stock ticker and research question are required.")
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
        print("TOOL EXECUTION HISTORY")
        print("=" * 60)

        for item in result["execution_history"]:

            print(
                f"Step {item['step']}: "
                f"{item['tool']} "
                f"[{item['status']}]"
            )

        print("\n" + "=" * 60)
        print("LANGGRAPH WORKFLOW RESULTS")
        print("=" * 60)

        print("Ticker:", result["ticker"])

        print("Status:", result["status"])

        print("Tools Executed:", result["step_count"])

        print(
            "Semantic Report ID:",
            result["semantic_report_id"]
        )

        print(
            "Episode ID:",
            result["episode_id"]
        )

        assert result["status"] == "completed"
        assert result["final_report"].strip()
        assert result["semantic_report_id"]
        assert result["episode_id"]

        print("\nALL WORKFLOW CHECKS PASSED!")

    except Exception as error:

        print("\nLANGGRAPH WORKFLOW TEST FAILED!")
        print("Error:", error)


if __name__ == "__main__":
    main()