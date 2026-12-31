from app.multi_agent.multi_agent_graph import (
    MultiAgentResearchGraph
)


def main():

    print("=" * 60)
    print("MILESTONE 22: MULTI-AGENT RESEARCH TEST")
    print("=" * 60)

    ticker = input(
        "\nEnter Stock Symbol: "
    ).strip().upper()

    if not ticker:
        raise ValueError(
            "Stock ticker is required"
        )

    query = input(
        "Enter Research Question: "
    ).strip()

    if not query:
        raise ValueError(
            "Research question is required"
        )

    print("\nInitializing Multi-Agent Workflow...")

    from app.multi_agent.gemini_adapter import GeminiAdapter

    try:

        gemini_client = GeminiAdapter()

        print("\nGemini Synthesis: ENABLED")

    except Exception as error:

        gemini_client = None

        print(
            "\nGemini Synthesis: FALLBACK MODE"
        )

        print(
            "Reason:",
            str(error)
        )

    agent = MultiAgentResearchGraph(
        ticker=ticker,
        gemini_client=gemini_client
    )

    result = agent.run(query)

    print(
        "\nCheckpoint Thread ID:",
        result["thread_id"]
    )

    print("\n" + "=" * 60)
    print("MULTI-AGENT EXECUTION RESULTS")
    print("=" * 60)

    for name in (
        "financial_result",
        "sec_result",
        "news_result"
    ):

        execution = result.get(
            name, {}
        )

        print(
            name,
            ":",
            execution.get("status")
        )

    print("\nEvidence Summary:")

    evidence = result.get(
        "evidence_result", {}
    )

    print(
        "Status:",
        evidence.get("status")
    )

    print(
        "Sources Found:",
        evidence.get("sources_found")
    )

    print(
        "Warnings:",
        evidence.get("warnings")
    )

    print("\n" + "=" * 60)
    print("FINAL RESEARCH REPORT")
    print("=" * 60)

    print(
        result.get(
            "final_report", ""
        )
    )

    assert result["status"] == "completed"

    memory = result.get(
        "memory_result", {}
    )

    assert memory.get("status") == "saved"

    print("\nMemory Save Status:", memory["status"])
    print("Report ID:", memory["report_id"])
    print("Episode ID:", memory["episode_id"])

    assert result["final_report"]

    assert result["evidence_result"]

    print("\nMULTI-AGENT WORKFLOW TEST COMPLETED!")

    saved_state = agent.get_workflow_state(
        result["thread_id"]
    )

    assert saved_state["values"]["status"] == "completed"

    print(
        "Checkpoint Persistence: PASSED"
    )

    agent.close()


if __name__ == "__main__":
    main()