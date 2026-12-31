import json

from app.multi_agent.memory_adapter import (
    MultiAgentMemoryAdapter
)


def get_research_history(limit=50):

    adapter = MultiAgentMemoryAdapter()

    return adapter.list_reports(
        limit=limit
    )


def get_saved_report(report_id):

    adapter = MultiAgentMemoryAdapter()

    return adapter.get_report(
        report_id
    )


def export_report_json(report):

    return json.dumps(
        report,
        indent=4,
        default=str
    )