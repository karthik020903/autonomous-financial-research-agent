from app.multi_agent.memory_adapter import (
    MultiAgentMemoryAdapter
)


def main():

    print("=" * 60)
    print("MULTI-AGENT MEMORY INTEGRATION TEST")
    print("=" * 60)

    adapter = MultiAgentMemoryAdapter()

    sample_state = {
        "ticker": "MSFT",
        "query": "Test research memory persistence",
        "final_report": "Synthetic test report",
        "evidence_result": {
            "status": "test",
            "sources_found": 0
        },
        "execution_history": [
            {
                "agent": "financial",
                "status": "success"
            },
            {
                "agent": "sec",
                "status": "success"
            },
            {
                "agent": "news",
                "status": "success"
            }
        ]
    }

    result = adapter.save(
        sample_state
    )

    assert result["status"] == "saved"

    print("\nMemory Save: PASSED")

    report = adapter.get_report(
        result["report_id"]
    )

    assert report is not None

    assert (
        report["report_text"]
        == "Synthetic test report"
    )

    print("Report Retrieval: PASSED")

    episode = adapter.get_episode(
        result["episode_id"]
    )

    assert episode is not None

    assert len(
        episode["execution_history"]
    ) == 3

    print("Episode Retrieval: PASSED")

    print("\n" + "=" * 60)
    print("ALL MULTI-AGENT MEMORY TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    main()