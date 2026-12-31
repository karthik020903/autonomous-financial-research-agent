import os
import sqlite3
import tempfile
import unittest

from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver


class ResearchState(TypedDict):
    company: str
    stage: str
    financial_score: int
    report: str


def financial_node(state: ResearchState):
    return {
        "stage": "financial_complete",
        "financial_score": 95,
    }


def report_node(state: ResearchState):
    return {
        "stage": "report_complete",
        "report": (
            f"Research report for {state['company']}"
        ),
    }


def create_graph(checkpointer, interrupt_before=None):
    builder = StateGraph(ResearchState)

    builder.add_node("financial", financial_node)
    builder.add_node("report", report_node)

    builder.add_edge(START, "financial")
    builder.add_edge("financial", "report")
    builder.add_edge("report", END)

    return builder.compile(
        checkpointer=checkpointer,
        interrupt_before=interrupt_before or [],
    )


class CheckpointRecoveryTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.db_path = os.path.join(
            self.temp_dir.name,
            "checkpoint_test.sqlite"
        )

        self.connection = sqlite3.connect(
            self.db_path,
            check_same_thread=False
        )

        self.checkpointer = SqliteSaver(self.connection)
        self.graph = create_graph(self.checkpointer)

        self.initial_state = {
            "company": "MSFT",
            "stage": "started",
            "financial_score": 0,
            "report": "",
        }

    def tearDown(self):
        self.connection.close()
        self.temp_dir.cleanup()

    def config(self, thread_id):
        return {
            "configurable": {
                "thread_id": thread_id
            }
        }

    def test_checkpoint_creation(self):
        config = self.config("creation")

        self.graph.invoke(
            self.initial_state,
            config
        )

        snapshot = self.graph.get_state(config)

        self.assertIsNotNone(snapshot)
        self.assertEqual(
            snapshot.values["company"],
            "MSFT"
        )

    def test_persistent_storage(self):
        config = self.config("persistence")

        self.graph.invoke(
            self.initial_state,
            config
        )

        # Reopen the same database with another connection.
        new_connection = sqlite3.connect(
            self.db_path,
            check_same_thread=False
        )

        try:
            new_checkpointer = SqliteSaver(new_connection)
            new_graph = create_graph(new_checkpointer)

            snapshot = new_graph.get_state(config)

            self.assertEqual(
                snapshot.values["stage"],
                "report_complete"
            )

        finally:
            new_connection.close()

    def test_state_retrieval(self):
        config = self.config("retrieval")

        self.graph.invoke(
            self.initial_state,
            config
        )

        snapshot = self.graph.get_state(config)

        self.assertEqual(
            snapshot.values["financial_score"],
            95
        )

        self.assertIn(
            "MSFT",
            snapshot.values["report"]
        )

    def test_interrupted_workflow_recovery(self):
        config = self.config("interruption")

        interrupted_graph = create_graph(
            self.checkpointer,
            interrupt_before=["report"]
        )

        interrupted_graph.invoke(
            self.initial_state,
            config
        )

        snapshot = interrupted_graph.get_state(config)

        self.assertEqual(
            snapshot.values["stage"],
            "financial_complete"
        )

        self.assertIn(
            "report",
            snapshot.next
        )

        # Resume using a graph without the interrupt.
        resumed_graph = create_graph(self.checkpointer)

        resumed_graph.invoke(None, config)

        recovered = resumed_graph.get_state(config)

        self.assertEqual(
            recovered.values["stage"],
            "report_complete"
        )

        self.assertIn(
            "MSFT",
            recovered.values["report"]
        )

    def test_state_consistency(self):
        config = self.config("consistency")

        self.graph.invoke(
            self.initial_state,
            config
        )

        first = self.graph.get_state(config).values.copy()
        second = self.graph.get_state(config).values.copy()

        self.assertEqual(first, second)

    def test_invalid_checkpoint(self):
        config = self.config("nonexistent-thread")

        snapshot = self.graph.get_state(config)

        self.assertEqual(
            snapshot.values,
            {}
        )

    def test_thread_isolation(self):
        config_a = self.config("company-a")
        config_b = self.config("company-b")

        state_a = self.initial_state.copy()
        state_b = self.initial_state.copy()

        state_a["company"] = "MSFT"
        state_b["company"] = "AAPL"

        self.graph.invoke(state_a, config_a)
        self.graph.invoke(state_b, config_b)

        snapshot_a = self.graph.get_state(config_a)
        snapshot_b = self.graph.get_state(config_b)

        self.assertEqual(
            snapshot_a.values["company"],
            "MSFT"
        )

        self.assertEqual(
            snapshot_b.values["company"],
            "AAPL"
        )

        self.assertNotEqual(
            snapshot_a.values["report"],
            snapshot_b.values["report"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)