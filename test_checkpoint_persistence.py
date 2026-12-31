from app.multi_agent.checkpoint_manager import (
    CheckpointManager
)

from app.multi_agent.multi_agent_graph import (
    MultiAgentResearchGraph
)


def main():

    print("=" * 60)
    print("MILESTONE 23: CHECKPOINT PERSISTENCE TEST")
    print("=" * 60)

    manager = CheckpointManager()

    thread_id = manager.new_thread_id()

    manager.close()

    print("\nGenerated Thread ID:", thread_id)

    print("\nTEST 1: RUN WORKFLOW")

    agent = MultiAgentResearchGraph(
        ticker="MSFT"
    )

    result = agent.run(
        query=(
            "Analyze Microsoft's FY2026 financial "
            "performance and SEC risks."
        ),
        thread_id=thread_id
    )

    assert result["status"] == "completed"

    print("Workflow Execution: PASSED")

    agent.close()

    print("\nTEST 2: REOPEN CHECKPOINT DATABASE")

    restored_agent = MultiAgentResearchGraph(
        ticker="MSFT"
    )

    saved_state = restored_agent.get_workflow_state(
        thread_id
    )

    assert saved_state["values"]

    assert saved_state["values"]["status"] == "completed"

    print("Checkpoint Reload: PASSED")

    print("\nTEST 3: RESUME COMPLETED WORKFLOW")

    resumed = restored_agent.resume(
        thread_id
    )

    assert resumed["status"] == "completed"

    assert resumed["thread_id"] == thread_id

    print("Completed Workflow Recovery: PASSED")

    print("\nTEST 4: VERIFY SAVED REPORT")

    assert resumed["final_report"]

    assert (
        resumed["memory_result"]["status"]
        == "saved"
    )

    print("Saved Report Recovery: PASSED")

    restored_agent.close()

    print("\n" + "=" * 60)
    print("ALL CHECKPOINT PERSISTENCE TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    main()