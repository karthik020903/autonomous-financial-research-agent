# Autonomous Financial Research Agent

An AI-powered multi-agent financial research application built using Python, LangGraph, Gemini, SEC EDGAR, Yahoo Finance, and Streamlit.

The application retrieves financial data, analyzes regulatory filings, cross-checks financial metrics, synthesizes research reports, and maintains persistent research memory.

## Key Features

- Multi-agent financial research workflow
- SEC EDGAR XBRL financial data extraction
- Yahoo Finance integration
- Cross-source financial verification
- SEC 10-K filing analysis
- Gemini-powered research report generation
- Evidence and source tracking
- LangGraph checkpoint recovery
- Persistent research history
- Streamlit dashboard
- Automated evaluation framework
- API retry handling and structured logging
- Docker containerization

## Technology Stack

- Python 3.11
- LangGraph
- Google Gemini
- SEC EDGAR APIs
- Yahoo Finance
- Streamlit
- SQLite
- ChromaDB
- Docker

## Automated Evaluation

The project includes automated tests covering:

- Financial verification
- Multi-agent reliability
- SEC evidence handling
- Report quality
- Checkpoint recovery
- Environment configuration
- Logging
- API retry handling
- Reporting-period safety

The latest verified automated evaluation run passed 56 tests, with one live integration test skipped.

## Important Limitations

- Financial comparisons require compatible reporting periods.
- SEC section extraction is not independently verified.
- Matching financial values do not establish complete source independence.
- Automated tests primarily use synthetic or mocked data.
- The application is a portfolio prototype, not a production-certified financial analysis platform.

## Architecture

For detailed system architecture, workflow components,
memory design, and deployment information, see
ARCHITECTURE.md.

## Run Locally

Install dependencies:

```bash
pip install -r requirements.txt

