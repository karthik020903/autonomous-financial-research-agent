# Autonomous Financial Research Agent
## System Architecture

### 1. Overview

The Autonomous Financial Research Agent is a Python-based,
multi-agent financial research application.

It combines financial data, SEC regulatory filings, market news,
and LLM-based synthesis to generate structured research reports.

The system uses LangGraph for workflow orchestration and
Streamlit for its user interface.

### 2. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| Agent Orchestration | LangGraph |
| LLM | Google Gemini |
| Financial Data | Yahoo Finance |
| Regulatory Data | SEC EDGAR and XBRL |
| Dashboard | Streamlit |
| Checkpoint Storage | SQLite |
| Semantic Memory | ChromaDB |
| Containerization | Docker |
| Testing | Python unittest |

### 3. Multi-Agent Architecture

The system contains three specialist research agents:

**Financial Analysis Agent**
- Retrieves SEC XBRL financial records.
- Retrieves Yahoo Finance financial statements.
- Normalizes financial metrics.
- Compares values across sources.
- Identifies conflicts and reporting-period mismatches.

**SEC Filing Analysis Agent**
- Retrieves SEC filing metadata.
- Downloads relevant filing documents.
- Extracts candidate Risk Factors and MD&A sections.
- Preserves filing URLs and extraction limitations.

**Market News Research Agent**
- Retrieves recent company-related news.
- Collects article titles and source URLs.
- Supplies market context to report synthesis.

### 4. Workflow Orchestration

The multi-agent workflow is implemented in:

`app/multi_agent/multi_agent_graph.py`

The specialist agents are coordinated through:

`app/multi_agent/specialist_agents.py`

Workflow stages:

1. Receive ticker and research question.
2. Initialize specialist agents.
3. Execute financial, SEC, and news research.
4. Perform cross-source financial verification.
5. Aggregate evidence and source references.
6. Generate a research report using Gemini.
7. Save research memory and workflow checkpoints.
8. Return results to the Streamlit dashboard.

### 5. Financial Verification

Implementation:

`app/tools/financial_crosscheck_tool.py`

Validation:

`app/validation/cross_source_validator.py`

The system compares:

- Revenue
- Net income
- Total assets
- Total liabilities
- Stockholders' equity

Comparison checks include:

- Metric identity
- Numerical values
- Currency units
- Reporting periods
- Source information

Reporting-period mismatches are classified as
`not_comparable`, rather than automatically matched.

A financial verification status of `matched` applies only
to the observations successfully compared.

### 6. SEC Evidence Processing

Relevant modules:

- `app/tools/sec_edgar_tool.py`
- `app/tools/sec_xbrl_tool.py`
- `app/tools/sec_content_tool.py`
- `app/tools/sec_filing_analyzer.py`

The system retrieves filing metadata, XBRL financial records,
and candidate disclosure excerpts.

SEC section extraction is not independently verified.
Extracted passages may be incomplete or truncated.

### 7. Evidence Verification

Implementation:

`app/multi_agent/evidence_agent.py`

The evidence verification component:

- Collects source references.
- Tracks successful and failed agent responses.
- Identifies missing source URLs.
- Flags financial conflicts.
- Reports SEC extraction limitations.

Source availability does not guarantee factual accuracy
or complete source independence.

### 8. Report Generation

Implementation:

`app/multi_agent/synthesis_agent.py`

Gemini synthesizes information from specialist-agent results.

Generated reports may contain:

- Executive summary
- Financial analysis
- SEC risk analysis
- Market news analysis
- Evidence verification
- Limitations and conclusion

Reports are intended for research purposes.

### 9. Memory and Checkpointing

The system uses:

**SQLite**
- Persistent research history
- Workflow checkpoints
- Checkpoint inspection and recovery

**ChromaDB**
- Semantic research memory

Checkpoint management:

`app/multi_agent/checkpoint_manager.py`

Research memory:

`app/memory/memory_manager.py`

Checkpoint recovery is available through the Streamlit dashboard.

### 10. Streamlit Dashboard

Main application:

`streamlit_app.py`

Dashboard pages:

1. Research Dashboard
2. Research History
3. Checkpoint Recovery
4. Automated Evaluation

Supported functionality includes:

- Running financial research
- Viewing verification results
- Inspecting evidence sources
- Viewing saved reports
- Downloading Markdown and JSON reports
- Inspecting saved workflow checkpoints
- Viewing automated evaluation results

### 11. Reliability and Monitoring

Relevant modules:

- `app/resilience/retry_handler.py`
- `app/resilience/http_retry.py`
- `app/monitoring/logger.py`

Reliability features include:

- Bounded API retries
- Exponential backoff
- Temporary failure handling
- Rate-limit handling
- Structured JSON logging
- Rotating application logs

### 12. Automated Evaluation

Evaluation directory:

`evaluation/`

The evaluation suite covers:

- Financial verification
- Multi-agent response handling
- SEC evidence processing
- Report quality checks
- Checkpoint recovery
- Environment configuration
- Logging
- API retries
- Reporting-period safety

A previous automated evaluation run passed 56 tests,
with one live integration test skipped.

Most automated tests use mocked or synthetic data.

### 13. Docker Architecture

The application runs inside a Python 3.11 Docker image.

The container exposes Streamlit on port `8501`.

Persistent Docker volumes are used for:

| Container Path | Purpose |
|---|---|
| `/app/data` | Research data and checkpoints |
| `/app/chroma_db` | Semantic memory |
| `/app/logs` | Application logs |

Environment variables are supplied at runtime.

The `.env` file must not be committed to GitHub.

### 14. Known Limitations

- SEC section extraction is not independently verified.
- Financial reporting periods can differ between providers.
- Missing evidence is not considered successful verification.
- Gemini-generated reports require factual review.
- Automated tests do not guarantee production reliability.
- Docker deployment has been tested locally.
- The application is not a production-certified financial platform.

### 15. Future Improvements

- Automatic fiscal-period discovery
- Stronger source-level evidence validation
- Additional financial data providers
- Expanded integration testing
- Cloud deployment
- Authentication and access controls
- Improved monitoring and observability

---

This project is a developed portfolio prototype for
AI-powered financial research and multi-agent engineering.

It does not provide personalized investment advice.