import json
from pathlib import Path

import streamlit as st

from app.multi_agent.multi_agent_graph import (
    MultiAgentResearchGraph
)

from app.multi_agent.gemini_adapter import (
    GeminiAdapter
)

from app.monitoring.logger import (
    get_logger
)

from dashboard.utils.history import (
    get_research_history,
    get_saved_report,
    export_report_json
)

from dashboard.utils.report_formatter import (
    format_research_report
)


# ==========================================
# LOGGING CONFIGURATION
# ==========================================

logger = get_logger()


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Autonomous Financial Research Agent",
    page_icon="📊",
    layout="wide"
)

st.title("Autonomous Financial Research Agent")

st.caption(
    "Multi-Agent Financial Research powered by "
    "LangGraph, Gemini, SEC EDGAR and Yahoo Finance"
)


# ==========================================
# SESSION STATE
# ==========================================

if "research_result" not in st.session_state:
    st.session_state.research_result = None

if "selected_report" not in st.session_state:
    st.session_state.selected_report = None


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.header("Research Configuration")

ticker = st.sidebar.text_input(
    "Stock Symbol",
    value="MSFT"
).strip().upper()

query = st.sidebar.text_area(
    "Research Question",
    value=(
        "Analyze Microsoft's FY2026 financial performance, "
        "SEC risks, and recent market developments."
    ),
    height=150
)

run_button = st.sidebar.button(
    "Run AI Research",
    type="primary"
)


# ==========================================
# RUN RESEARCH
# ==========================================

if run_button:

    if not ticker or not query.strip():

        st.error(
            "Please enter a stock symbol and research question."
        )

        logger.warning(
            "Research rejected: missing ticker or query"
        )

    else:

        agent = None

        try:

            logger.info(
                "Research started for ticker=%s",
                ticker
            )

            with st.spinner(
                "Running multi-agent financial research..."
            ):

                gemini_client = GeminiAdapter()

                agent = MultiAgentResearchGraph(
                    ticker=ticker,
                    gemini_client=gemini_client
                )

                result = agent.run(query)

                st.session_state.research_result = result
                st.session_state.selected_report = None

            logger.info(
                "Research completed for ticker=%s",
                ticker
            )

            st.success(
                "Research completed successfully!"
            )

        except Exception as error:

            logger.exception(
                "Research failed for ticker=%s",
                ticker
            )

            st.error(
                f"Research failed: {error}"
            )

        finally:

            if agent is not None:

                try:
                    agent.close()

                except Exception:
                    logger.exception(
                        "Failed to close research agent"
                    )


# ==========================================
# NAVIGATION
# ==========================================

page = st.sidebar.radio(
    "Navigation",
    [
        "Research Dashboard",
        "Research History",
        "Checkpoint Recovery",
        "Automated Evaluation"
    ]
)


# ==========================================
# RESEARCH DASHBOARD
# ==========================================

if page == "Research Dashboard":

    result = st.session_state.research_result

    if result:

        st.subheader(
            "Research Execution Summary"
        )

        financial = result.get(
            "financial_result", {}
        ).get("result", {})

        evidence = result.get(
            "evidence_result", {}
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Financial Matches",
            financial.get("matched_count", 0)
        )

        col2.metric(
            "Financial Conflicts",
            financial.get("conflict_count", 0)
        )

        col3.metric(
            "Sources Found",
            evidence.get("sources_found", 0)
        )

        col4.metric(
            "Workflow Status",
            result.get("status", "unknown")
        )

        verification_status = financial.get(
            "status", "unknown"
        )

        if verification_status == "matched":

            st.success(
                "Financial verification: "
                "All compared metrics matched."
            )

        elif verification_status == "conflicts_detected":

            st.error(
                "Financial verification: "
                "Conflicting figures detected."
            )

        else:

            st.warning(
                "Financial verification is incomplete."
            )

        st.divider()

        tab1, tab2, tab3 = st.tabs([
            "Research Report",
            "Financial Verification",
            "Evidence & Sources"
        ])

        # ==================================
        # RESEARCH REPORT
        # ==================================

        with tab1:

            report_text = result.get(
                "final_report", ""
            )

            formatted_report = format_research_report(
                report_text
            )

            st.markdown(
                formatted_report
            )

            st.download_button(
                "Download Report (Markdown)",
                data=formatted_report,
                file_name=(
                    f"{ticker}_research_report.md"
                ),
                mime="text/markdown"
            )

            st.download_button(
                "Download Results (JSON)",
                data=json.dumps(
                    result,
                    indent=4,
                    default=str
                ),
                file_name=(
                    f"{ticker}_research_results.json"
                ),
                mime="application/json"
            )

        # ==================================
        # FINANCIAL VERIFICATION
        # ==================================

        with tab2:

            st.subheader(
                "Financial Cross-Source Verification"
            )

            st.write(
                "Status:",
                financial.get("status")
            )

            comparisons = financial.get(
                "comparisons", []
            )

            if comparisons:

                formatted_comparisons = []

                for item in comparisons:

                    formatted_comparisons.append({
                        "Metric": item.get("metric"),
                        "SEC Value": item.get(
                            "value_source_1"
                        ),
                        "Yahoo Value": item.get(
                            "value_source_2"
                        ),
                        "Difference (%)": item.get(
                            "relative_difference_pct"
                        ),
                        "Status": item.get("status")
                    })

                st.dataframe(
                    formatted_comparisons,
                    width="stretch",
                    hide_index=True
                )

            else:

                st.warning(
                    "No financial comparisons available."
                )

        # ==================================
        # EVIDENCE AND SOURCES
        # ==================================

        with tab3:

            st.subheader(
                "Evidence Verification"
            )

            st.write(
                "Status:",
                evidence.get("status")
            )

            warnings = evidence.get(
                "warnings", []
            )

            for warning in warnings:
                st.warning(warning)

            sources = evidence.get(
                "sources", []
            )

            if sources:

                st.dataframe(
                    sources,
                    width="stretch"
                )

            else:

                st.info(
                    "No evidence sources available."
                )

        st.divider()

        st.subheader("Workflow Details")

        st.write(
            "Thread ID:",
            result.get("thread_id")
        )

        st.write(
            "Memory:",
            result.get("memory_result", {})
        )

    else:

        st.info(
            "Enter a stock symbol and research question, "
            "then click Run AI Research."
        )


# ==========================================
# RESEARCH HISTORY
# ==========================================

elif page == "Research History":

    st.header("Saved Research History")

    try:

        reports = get_research_history()

        if not reports:

            st.info(
                "No saved research reports found."
            )

        else:

            options = {
                (
                    f"{item['ticker']} | "
                    f"{item['created_at']} | "
                    f"{item['research_question'][:60]}"
                ): item["report_id"]
                for item in reports
            }

            selected_label = st.selectbox(
                "Select Saved Report",
                list(options.keys())
            )

            selected_id = options[selected_label]

            if st.button("Open Saved Report"):

                logger.info(
                    "Opening saved report"
                )

                st.session_state.selected_report = (
                    get_saved_report(selected_id)
                )

            report = st.session_state.selected_report

            if report:

                st.subheader(
                    f"Research Report: {report['ticker']}"
                )

                st.write(
                    "Created At:",
                    report["created_at"]
                )

                st.write(
                    "Research Question:",
                    report["research_question"]
                )

                formatted_saved_report = (
                    format_research_report(
                        report["report_text"]
                    )
                )

                st.markdown(
                    formatted_saved_report
                )

                st.download_button(
                    "Download Saved Report",
                    data=formatted_saved_report,
                    file_name=(
                        f"{report['ticker']}_saved_report.md"
                    ),
                    mime="text/markdown"
                )

                st.download_button(
                    "Download Saved Report JSON",
                    data=export_report_json(report),
                    file_name=(
                        f"{report['ticker']}_saved_report.json"
                    ),
                    mime="application/json"
                )

    except Exception as error:

        logger.exception(
            "Failed to load research history"
        )

        st.error(
            f"Unable to load research history: {error}"
        )


# ==========================================
# CHECKPOINT RECOVERY
# ==========================================

elif page == "Checkpoint Recovery":

    st.header("LangGraph Checkpoint Recovery")

    st.write(
        "Inspect or resume an existing research workflow."
    )

    thread_id = st.text_input(
        "Checkpoint Thread ID"
    ).strip()

    checkpoint_ticker = st.text_input(
        "Checkpoint Stock Symbol",
        value="MSFT"
    ).strip().upper()

    # ==================================
    # INSPECT CHECKPOINT
    # ==================================

    if st.button("Inspect Checkpoint"):

        if not thread_id:

            st.warning(
                "Enter a checkpoint thread ID."
            )

        else:

            agent = None

            try:

                logger.info(
                    "Checkpoint inspection started"
                )

                agent = MultiAgentResearchGraph(
                    ticker=checkpoint_ticker
                )

                snapshot = agent.get_workflow_state(
                    thread_id
                )

                if not snapshot["values"]:

                    st.warning(
                        "No checkpoint found."
                    )

                    logger.warning(
                        "Checkpoint inspection: no state found"
                    )

                else:

                    st.success(
                        "Checkpoint found."
                    )

                    logger.info(
                        "Checkpoint inspection completed"
                    )

                    st.write(
                        "Workflow Status:",
                        snapshot["values"].get(
                            "status"
                        )
                    )

                    st.write(
                        "Next Nodes:",
                        snapshot["next"]
                    )

                    st.json(
                        snapshot["metadata"] or {}
                    )

            except Exception as error:

                logger.exception(
                    "Checkpoint inspection failed"
                )

                st.error(str(error))

            finally:

                if agent is not None:

                    try:
                        agent.close()

                    except Exception:
                        logger.exception(
                            "Failed to close checkpoint agent"
                        )

    # ==================================
    # RESUME CHECKPOINT
    # ==================================

    if st.button("Resume Research"):

        if not thread_id:

            st.warning(
                "Enter a checkpoint thread ID."
            )

        else:

            agent = None

            try:

                logger.info(
                    "Checkpoint recovery started"
                )

                gemini_client = GeminiAdapter()

                agent = MultiAgentResearchGraph(
                    ticker=checkpoint_ticker,
                    gemini_client=gemini_client
                )

                with st.spinner(
                    "Resuming saved workflow..."
                ):

                    result = agent.resume(
                        thread_id
                    )

                st.session_state.research_result = result

                logger.info(
                    "Checkpoint recovery completed"
                )

                st.success(
                    "Workflow recovered successfully."
                )

                st.write(
                    "Status:",
                    result.get("status")
                )

                st.markdown(
                    format_research_report(
                        result.get(
                            "final_report", ""
                        )
                    )
                )

            except Exception as error:

                logger.exception(
                    "Checkpoint recovery failed"
                )

                st.error(
                    f"Recovery failed: {error}"
                )

            finally:

                if agent is not None:

                    try:
                        agent.close()

                    except Exception:
                        logger.exception(
                            "Failed to close recovery agent"
                        )


# ==========================================
# AUTOMATED EVALUATION
# ==========================================

elif page == "Automated Evaluation":

    st.header("Automated Evaluation Dashboard")

    st.caption(
        "Financial verification, multi-agent reliability, "
        "SEC evidence, report quality and checkpoint recovery."
    )

    evaluation_path = (
        Path(__file__).resolve().parent
        / "evaluation"
        / "final_evaluation_report.json"
    )

    if not evaluation_path.exists():

        st.info(
            "No evaluation report found. "
            "Run: python3.11 -m evaluation.run_evaluation"
        )

    else:

        try:

            with open(
                evaluation_path,
                "r",
                encoding="utf-8"
            ) as file:

                evaluation_data = json.load(file)

            summary = evaluation_data.get(
                "summary", {}
            )

            # ==================================
            # EVALUATION METRICS
            # ==================================

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Total Tests",
                summary.get("total_tests", 0)
            )

            col2.metric(
                "Passed",
                summary.get("passed", 0)
            )

            col3.metric(
                "Failed",
                summary.get("failed", 0)
            )

            col4.metric(
                "Pass Rate",
                f"{summary.get('pass_rate', 0)}%"
            )

            if summary.get("overall_success"):

                st.success(
                    "All automated evaluation tests passed."
                )

            else:

                st.warning(
                    "Some evaluation tests require attention."
                )

            st.divider()

            # ==================================
            # EVALUATION CATEGORY RESULTS
            # ==================================

            st.subheader(
                "Evaluation Category Results"
            )

            groups = evaluation_data.get(
                "groups", {}
            )

            table_data = []

            for name, group in groups.items():

                table_data.append({
                    "Evaluation": name,
                    "Tests": group.get("tests_run", 0),
                    "Passed": group.get("passed", 0),
                    "Failed": group.get("failed", 0),
                    "Errors": group.get("errors", 0),
                    "Skipped": group.get("skipped", 0)
                })

            if table_data:

                st.dataframe(
                    table_data,
                    width="stretch",
                    hide_index=True
                )

            else:

                st.warning(
                    "No evaluation category results available."
                )

            st.caption(
                "Evaluation generated: "
                + evaluation_data.get(
                    "evaluation_timestamp",
                    "Unknown"
                )
            )

            st.divider()

            # ==================================
            # EVALUATION DOWNLOADS
            # ==================================

            st.subheader(
                "Download Evaluation Reports"
            )

            markdown_path = (
                evaluation_path.with_suffix(".md")
            )

            if markdown_path.exists():

                st.download_button(
                    "Download Evaluation Report (Markdown)",
                    data=markdown_path.read_text(
                        encoding="utf-8"
                    ),
                    file_name="final_evaluation_report.md",
                    mime="text/markdown"
                )

            st.download_button(
                "Download Evaluation Results (JSON)",
                data=json.dumps(
                    evaluation_data,
                    indent=2
                ),
                file_name="final_evaluation_report.json",
                mime="application/json"
            )

            # ==================================
            # EVALUATION LIMITATIONS
            # ==================================

            with st.expander(
                "Evaluation Limitations"
            ):

                for limitation in evaluation_data.get(
                    "limitations", []
                ):

                    st.write(
                        f"- {limitation}"
                    )

        except (OSError, json.JSONDecodeError) as error:

            logger.exception(
                "Failed to load evaluation report"
            )

            st.error(
                f"Unable to load evaluation report: {error}"
            )