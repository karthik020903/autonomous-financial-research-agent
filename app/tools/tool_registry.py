from app.tools.financial_tool import FinancialTool
from app.tools.news_tool import NewsTool
from app.tools.sec_edgar_tool import SECEdgarTool
from app.memory.memory_manager import MemoryManager
from app.tools.sec_content_tool import SECContentTool
from app.tools.financial_crosscheck_tool import FinancialCrosscheckTool


class ToolRegistry:

    def __init__(self, ticker):

        self.ticker = ticker.strip().upper()

        if not self.ticker:
            raise ValueError("Stock ticker cannot be empty")

        self.tools = {}

        self._register_default_tools()

    # -----------------------------------------
    # TOOL REGISTRATION
    # -----------------------------------------

    def register_tool(self, name, function, description):

        if not callable(function):
            raise TypeError(
                f"Registered tool must be callable: {name}"
            )

        if name in self.tools:
            raise ValueError(
                f"Tool already registered: {name}"
            )

        self.tools[name] = {
            "function": function,
            "description": description
        }

    # -----------------------------------------
    # REGISTER AVAILABLE TOOLS
    # -----------------------------------------

    def _register_default_tools(self):

        financial_tool = FinancialTool(self.ticker)

        news_tool = NewsTool()

        sec_tool = SECEdgarTool()

        sec_content_tool = SECContentTool(
            self.ticker,
            sec_tool=sec_tool
        )

        memory_manager = MemoryManager()

        crosscheck_tool = FinancialCrosscheckTool(
            ticker=self.ticker,
            registry=self
        )

        self.register_tool(
            name="financial_crosscheck",
            function=crosscheck_tool.analyze,
            description=(
                "Compare SEC XBRL financial statements against "
                "another financial data provider. "
                "Check values, reporting periods, units, "
                "and source consistency. "
                "Report conflicts and missing verification."
            )
        )

        self.register_tool(
            name="company_information",
            function=financial_tool.get_company_info,
            description="Retrieve company name, sector, industry and country"
        )

        self.register_tool(
            name="stock_price",
            function=financial_tool.get_stock_price,
            description="Retrieve stock price, market capitalization and currency"
        )

        self.register_tool(
            name="financial_metrics",
            function=financial_tool.get_financial_metrics,
            description="Retrieve company revenue, net income, EPS and PE ratios"
        )

        self.register_tool(
            name="market_metrics",
            function=financial_tool.get_market_metrics,
            description="Retrieve beta, trading volume and 52-week price range"
        )

        self.register_tool(
            name="business_summary",
            function=financial_tool.get_business_summary,
            description="Retrieve company operations and business description"
        )

        self.register_tool(
            name="financial_news",
            function=lambda: news_tool.get_latest_news(
                self.ticker
            ),
            description="Retrieve recent financial news headlines"
        )

        self.register_tool(
            name="sec_filings",
            function=lambda: sec_tool.get_company_filings(
                self.ticker,
                limit=5
            ),
            description="Retrieve official SEC filing metadata and URLs"
        )

        self.register_tool(
            name="sec_filing_content",
            function=sec_content_tool.analyze,
            description=(
                "Retrieve actual SEC filing HTML and extract "
                "candidate Risk Factors and Management Discussion "
                "passages. Use when the research question requires "
                "details from regulatory disclosures, rather than "
                "filing metadata alone."
            )
        )

        self.register_tool(
            name="research_memory",
            function=lambda: memory_manager.search_semantic_memory(
                query=(
                    f"{self.ticker} financial performance "
                    "business opportunities and risks"
                ),
                ticker=self.ticker,
                limit=2
            ),
            description="Retrieve previous company research from ChromaDB"
        )

    # -----------------------------------------
    # LIST TOOLS
    # -----------------------------------------

    def list_tools(self):

        return [
            {
                "name": name,
                "description": details["description"]
            }
            for name, details in self.tools.items()
        ]

    # -----------------------------------------
    # EXECUTE TOOL
    # -----------------------------------------

    def execute_tool(self, tool_name):

        if tool_name not in self.tools:
            return {
                "tool": tool_name,
                "status": "error",
                "error": "Tool not registered"
            }

        try:

            function = self.tools[tool_name]["function"]

            result = function()

            return {
                "tool": tool_name,
                "status": "success",
                "result": result
            }

        except Exception as error:

            return {
                "tool": tool_name,
                "status": "error",
                "error": str(error)
            }

    # -----------------------------------------
    # EXECUTE MULTIPLE TOOLS
    # -----------------------------------------

    def execute_multiple_tools(self, tool_names):

        results = {}

        for tool_name in tool_names:

            results[tool_name] = self.execute_tool(
                tool_name
            )

        return results