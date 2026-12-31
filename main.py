from app.agents.research_agent import ResearchAgent


def main():

    print("=" * 60)
    print("AUTONOMOUS FINANCIAL RESEARCH AGENT")
    print("=" * 60)

    ticker = input(
        "\nEnter Stock Symbol: "
    ).strip().upper()

    if not ticker:
        print("Please enter a valid stock symbol.")
        return

    try:

        agent = ResearchAgent(ticker)

        report = agent.generate_report()

        print("\n" + "=" * 60)

        print(
            f"FINANCIAL RESEARCH REPORT: {ticker}"
        )

        print("=" * 60)

        print(report)

        print("\n" + "=" * 60)
        print("RESEARCH SESSION COMPLETED")
        print("=" * 60)

        episodes = (
            agent.memory_manager.get_episodes(ticker)
        )

        print(
            "\nTotal research episodes:",
            len(episodes)
        )

        print(
            "Total semantic reports:",
            agent.memory_manager.semantic_memory.get_total_reports()
        )

        print(
            "Current session activities:",
            len(
                agent.memory_manager.get_short_term_memory()
            )
        )

    except Exception as error:

        print("\nRESEARCH FAILED")

        print("Error:", error)


if __name__ == "__main__":
    main()