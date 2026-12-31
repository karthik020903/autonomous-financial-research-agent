from app.agents.agentic_research_agent import AgenticResearchAgent


def main():

    print("=" * 60)
    print("AUTONOMOUS FINANCIAL RESEARCH AGENT")
    print("=" * 60)

    ticker = input(
        "\nEnter Stock Symbol: "
    ).strip().upper()

    query = input(
        "Enter Research Question: "
    ).strip()

    if not ticker or not query:
        print("Ticker and question are required.")
        return

    try:

        agent = AgenticResearchAgent(ticker)

        result = agent.run(query)

        print("\n" + "=" * 60)
        print("AUTONOMOUS FINANCIAL RESEARCH REPORT")
        print("=" * 60)

        print(result["report"])

        print("\n" + "=" * 60)
        print("TOOL EXECUTION HISTORY")
        print("=" * 60)

        for item in result["tools_used"]:

            print(
                f"{item['tool']}: {item['status']}"
            )

        print("\n" + "=" * 60)
        print("RESEARCH MEMORY RESULTS")
        print("=" * 60)

        print(
            "Semantic Report ID:",
            result["semantic_report_id"]
        )

        print(
            "Episode ID:",
            result["episode_id"]
        )

        print(
            "Short-Term Activities:",
            result["short_term_activities"]
        )

        print("\n" + "=" * 60)
        print("AUTONOMOUS RESEARCH COMPLETED")
        print("=" * 60)

    except Exception as error:

        print("\nRESEARCH FAILED!")
        print("Error:", error)


if __name__ == "__main__":
    main()