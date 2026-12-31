import json
import streamlit as st

from app.multi_agent.multi_agent_graph import (
    MultiAgentResearchGraph
)

from app.multi_agent.gemini_adapter import (
    GeminiAdapter
)

from dashboard.utils.history import (
    get_research_history,
    get_saved_report,
    export_report_json
)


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

    else:

        agent = None

        try:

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

            st.success(
                "Research completed successfully!"
            )

        except Exception as error:

            st.error(
                f"Research failed: {error}"
            )

        finally:

            if agent is not None:
                agent.close()


# ==========================================
# NAVIGATION
# ==========================================

page = st.sidebar.radio(
    "Navigation",
    [
        "Research Dashboard",
        "Research History",
        "Checkpoint Recovery"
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

        st.divider()

        tab1, tab2, tab3 = st.tabs([
            "Research Report",
            "Financial Verification",
            "Evidence & Sources"
        ])

        with tab1:

            report_text = result.get(
                "final_report", ""
            )

            st.markdown(report_text)

            st.download_button(
                "Download Report (Markdown)",
                data=report_text,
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

                st.dataframe(
                    comparisons,
                    use_container_width=True
                )

            else:

                st.warning(
                    "No financial comparisons available."
                )

        with tab3:

            st.subheader(
                "Evidence Verification"
            )

            st.write(
                "Status:",
                evidence.get("status")
            )

            st.write(
                "Warnings:",
                evidence.get("warnings", [])
            )

            sources = evidence.get(
                "sources", []
            )

            if sources:

                st.dataframe(
                    sources,
                    use_container_width=True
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

            st.markdown(
                report["report_text"]
            )

            st.download_button(
                "Download Saved Report",
                data=report["report_text"],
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

    if st.button("Inspect Checkpoint"):

        if not thread_id:

            st.warning(
                "Enter a checkpoint thread ID."
            )

        else:

            agent = None

            try:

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

                else:

                    st.success(
                        "Checkpoint found."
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
                        snapshot["metadata"]
                        or {}
                    )

            except Exception as error:

                st.error(str(error))

            finally:

                if agent is not None:
                    agent.close()

    if st.button("Resume Research"):

        if not thread_id:

            st.warning(
                "Enter a checkpoint thread ID."
            )

        else:

            agent = None

            try:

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

                st.success(
                    "Workflow recovered successfully."
                )

                st.write(
                    "Status:",
                    result.get("status")
                )

                st.markdown(
                    result.get(
                        "final_report", ""
                    )
                )

            except Exception as error:

                st.error(
                    f"Recovery failed: {error}"
                )

            finally:

                if agent is not None:
                    agent.close()