from typing import TypedDict, Optional, Any


class ResearchState(TypedDict):

    ticker: str
    user_query: str
    research_timestamp: str

    available_tools: list[dict[str, str]]

    selected_tool: Optional[str]
    action: str
    reasoning: str

    observations: dict[str, Any]
    execution_history: list[dict[str, Any]]

    step_count: int
    max_steps: int

    financial_validation: Optional[dict[str, Any]]
    validation_warnings: list[str]
    validation_status: Optional[str]

    source_provenance: dict[str, Any]
    provenance_warnings: list[str]

    final_report: Optional[str]

    semantic_report_id: Optional[str]
    episode_id: Optional[str]

    status: str
    error: Optional[str]