from datetime import datetime, timezone

from app.tools.financial_tool import FinancialTool
from app.tools.news_tool import NewsTool
from app.tools.sec_edgar_tool import SECEdgarTool

from app.memory.memory_manager import MemoryManager
from app.reports.report_generator import ReportGenerator


class ResearchAgent:

    def __init__(self, ticker):

        self.ticker = ticker.strip().upper()

        if not self.ticker:
            raise ValueError("Stock ticker cannot be empty")

        # Financial data tool
        self.financial_tool = FinancialTool(self.ticker)

        # News retrieval tool
        self.news_tool = NewsTool()

        # SEC regulatory filings tool
        self.sec_tool = SECEdgarTool()

        # Three-layer memory manager
        self.memory_manager = MemoryManager()

        # Gemini research report generator
        self.report_generator = ReportGenerator()

    # -----------------------------------------
    # SHORT-TERM MEMORY
    # -----------------------------------------

    def record_activity(self, role, content):

        self.memory_manager.add_short_term_memory(
            role=role,
            content=content
        )

    # -----------------------------------------
    # HISTORICAL RESEARCH MEMORY
    # -----------------------------------------

    def retrieve_memory(self):

        previous_reports = (
            self.memory_manager.search_semantic_memory(
                query=(
                    f"{self.ticker} financial performance "
                    "business opportunities and risks"
                ),
                ticker=self.ticker,
                limit=2
            )
        )

        memory_context = []

        for item in previous_reports:

            metadata = item.get("metadata", {})

            memory_context.append({
                "ticker": metadata.get("ticker"),
                "timestamp": metadata.get("timestamp"),
                "report_excerpt": item.get("report", "")[:1500]
            })

        return memory_context

    # -----------------------------------------
    # FINANCIAL DATA COLLECTION
    # -----------------------------------------

    def collect_data(self):

        self.record_activity(
            "agent",
            "Starting financial data collection"
        )

        company_info = (
            self.financial_tool.get_company_info()
        )

        if not company_info.get("company_name"):

            raise ValueError(
                f"Invalid stock ticker: {self.ticker}"
            )

        research_data = {
            "ticker": self.ticker,

            "research_timestamp": datetime.now(
                timezone.utc
            ).isoformat(),

            "company_info": company_info,

            "stock_info":
                self.financial_tool.get_stock_price(),

            "financial_metrics":
                self.financial_tool.get_financial_metrics(),

            "market_metrics":
                self.financial_tool.get_market_metrics(),

            "business_summary":
                self.financial_tool.get_business_summary(),

            "latest_news":
                self.news_tool.get_latest_news(self.ticker)
        }

        self.record_activity(
            "agent",
            "Financial data and market news collected"
        )

        # Retrieve SEC filings
        try:

            research_data["sec_filings"] = (
                self.sec_tool.get_company_filings(
                    self.ticker,
                    limit=5
                )
            )

            self.record_activity(
                "agent",
                "SEC regulatory filing metadata retrieved"
            )

        except Exception as error:

            research_data["sec_filings"] = {
                "status": "unavailable",
                "error": str(error)
            }

            self.record_activity(
                "system",
                f"SEC retrieval failed: {error}"
            )

        return research_data

    # -----------------------------------------
    # COMPLETE RESEARCH WORKFLOW
    # -----------------------------------------

    def generate_report(self):

        try:

            # Create current research session
            self.memory_manager.clear_short_term_memory()

            self.record_activity(
                "user",
                f"Analyze {self.ticker}"
            )

            print("\nSearching previous research memory...")

            memory_context = self.retrieve_memory()

            print(
                f"Found {len(memory_context)} previous reports."
            )

            self.record_activity(
                "agent",
                f"Retrieved {len(memory_context)} previous reports"
            )

            # Collect fresh research data
            print("\nCollecting current financial information...")

            research_data = self.collect_data()

            # Generate AI research report
            print("\nGenerating AI research report...")

            self.record_activity(
                "agent",
                "Generating research analysis using Gemini"
            )

            report = self.report_generator.generate(
                research_data,
                memory_context=memory_context
            )

            if not report or not report.strip():
                raise RuntimeError(
                    "Gemini generated an empty report"
                )

            # Save the report in semantic and episodic memory
            print("\nSaving research session to memory...")

            summary = (
                f"Completed financial research for "
                f"{research_data['company_info']['company_name']}. "
                f"Collected financial data, market news, "
                f"and available SEC filing information."
            )

            save_result = (
                self.memory_manager.save_research_session(
                    ticker=self.ticker,
                    report=report,
                    summary=summary
                )
            )

            report_id = save_result[
                "semantic_memory"
            ]["report_id"]

            episode_id = save_result[
                "episodic_memory"
            ]["episode_id"]

            print("\nResearch memory saved successfully!")

            print("Report ID:", report_id)

            print("Episode ID:", episode_id)

            print(
                "\nShort-term memory records:",
                len(
                    self.memory_manager.get_short_term_memory()
                )
            )

            return report

        except Exception as error:

            self.record_activity(
                "system",
                f"Research failed: {error}"
            )

            raise