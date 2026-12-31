from app.tools.tool_registry import ToolRegistry


class SpecialistAgents:

    def __init__(self, ticker):

        self.ticker = ticker.upper().strip()

        self.registry = ToolRegistry(
            self.ticker
        )

    def run_tool(self, name):

        try:

            result = self.registry.execute_tool(
                name
            )

            return result

        except Exception as error:

            return {
                "tool": name,
                "status": "error",
                "error": str(error)
            }

    def financial_agent(self):

        print("\nMulti-Agent: Financial Analysis")

        return self.run_tool(
            "financial_crosscheck"
        )

    def sec_agent(self):

        print("\nMulti-Agent: SEC Filing Analysis")

        return self.run_tool(
            "sec_filing_content"
        )

    def news_agent(self):

        print("\nMulti-Agent: Market News Research")

        return self.run_tool(
            "financial_news"
        )