from typing import TypedDict, Any


class MultiAgentState(TypedDict, total=False):

    ticker: str
    query: str

    financial_result: dict[str, Any]
    sec_result: dict[str, Any]
    news_result: dict[str, Any]

    evidence_result: dict[str, Any]

    final_report: str

    execution_history: list[dict[str, Any]]

    memory_result: dict[str, Any]

    status: str