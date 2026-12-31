from langgraph.graph import StateGraph, START, END
from typing import TypedDict

from app.multi_agent.checkpoint_manager import (
    CheckpointManager
)


class TestState(TypedDict, total=False):

    value: int
    completed: bool


def step_one(state):

    print("Executing Step One")

    return {
        "value": state.get("value", 0) + 1
    }


def step_two(state):

    print("Executing Step Two")

    return {
        "value": state["value"] + 1,
        "completed": True
    }


def build_test_graph(checkpointer):

    workflow = StateGraph(
        TestState
    )

    workflow.add_node(
        "step_one",
        step_one
    )

    workflow.add_node(
        "step_two",
        step_two
    )

    workflow.add_edge(
        START,
        "step_one"
    )

    workflow.add_edge(
        "step_one",
        "step_two"
    )

    workflow.add_edge(
        "step_two",
        END
    )

    return workflow.compile(
        checkpointer=checkpointer,
        interrupt_before=["step_two"]
    )


def main():

    print("=" * 60)
    print("CHECKPOINT INTERRUPT AND RESUME TEST")
    print("=" * 60)

    manager = CheckpointManager()

    thread_id = manager.new_thread_id()

    config = manager.config(
        thread_id
    )

    graph = build_test_graph(
        manager.get_checkpointer()
    )

    print("\nTEST 1: EXECUTE UNTIL INTERRUPT")

    graph.invoke(
        {
            "value": 0,
            "completed": False
        },
        config=config
    )

    snapshot = graph.get_state(
        config
    )

    assert snapshot.values["value"] == 1

    assert "step_two" in snapshot.next

    print("Interrupt Checkpoint: PASSED")

    manager.close()

    print("\nTEST 2: REOPEN AND RESUME")

    restored_manager = CheckpointManager()

    restored_graph = build_test_graph(
        restored_manager.get_checkpointer()
    )

    restored_config = restored_manager.config(
        thread_id
    )

    result = restored_graph.invoke(
        None,
        config=restored_config
    )

    assert result["value"] == 2

    assert result["completed"] is True

    print("Interrupted Workflow Resume: PASSED")

    restored_manager.close()

    print("\n" + "=" * 60)
    print("ALL CHECKPOINT RESUME TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    main()