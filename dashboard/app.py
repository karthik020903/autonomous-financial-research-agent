import sys
from pathlib import Path

# Add project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) in sys.path:
    sys.path.remove(str(PROJECT_ROOT))

sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from app.multi_agent.multi_agent_graph import MultiAgentResearchGraph
from app.multi_agent.gemini_adapter import GeminiAdapter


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

if "research_result" not in st.session_state:
    st.session_state.research_result = None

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

result = st.session_state.research_result

if result:

    st.subheader("Research Execution Summary")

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

        st.markdown(
            result.get(
                "final_report",
                "No report generated."
            )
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