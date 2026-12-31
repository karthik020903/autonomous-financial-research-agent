from datetime import datetime, timezone

from app.agents.react_engine import ReActEngine
from app.memory.memory_manager import MemoryManager


class AgenticResearchAgent:

    def __init__(self, ticker):

        self.ticker = ticker.strip().upper()

        if not self.ticker:
            raise ValueError("Stock ticker cannot be empty")

        self.memory_manager = MemoryManager()

        self.react_engine = ReActEngine(
            ticker=self.ticker,
            max_steps=6
        )

    def record_activity(self, role, content):

        self.memory_manager.add_short_term_memory(
            role=role,
            content=content
        )

    def run(self, user_query):

        if not user_query or not user_query.strip():
            raise ValueError(
                "Research question cannot be empty"
            )

        self.memory_manager.clear_short_term_memory()

        self.record_activity(
            "user",
            user_query
        )

        research_timestamp = datetime.now(
            timezone.utc
        ).isoformat()

        print("\nInitializing Autonomous Research Agent...")

        try:

            # Execute ReAct reasoning workflow

            result = self.react_engine.run(
                user_query
            )

            # Record tool execution activities

            for execution in result["execution_history"]:

                self.record_activity(
                    "agent",
                    (
                        f"Tool: {execution['tool']} | "
                        f"Status: {execution['status']}"
                    )
                )

            report = result["answer"]

            if not isinstance(report, str) or not report.strip():
                raise RuntimeError(
                    "Research agent generated an empty report."
                )

            self.record_activity(
                "agent",
                "AI research answer generated"
            )

            # Create research session summary

            successful_tools = [
                item["tool"]
                for item in result["execution_history"]
                if item["status"] == "success"
            ]

            summary = (
                f"Autonomous research session for {self.ticker}. "
                f"Question: {user_query[:300]}. "
                f"Tools executed: {', '.join(successful_tools)}."
            )

            # Save research to semantic and episodic memory

            print("\nSaving autonomous research session...")

            memory_result = (
                self.memory_manager.save_research_session(
                    ticker=self.ticker,
                    report=report,
                    summary=summary
                )
            )

            self.record_activity(
                "agent",
                "Research session saved to persistent memory"
            )

            return {
                "ticker": self.ticker,
                "query": user_query,
                "timestamp": research_timestamp,
                "report": report,
                "tools_used": result["execution_history"],
                "observations": result["observations"],
                "semantic_report_id": memory_result[
                    "semantic_memory"
                ]["report_id"],
                "episode_id": memory_result[
                    "episodic_memory"
                ]["episode_id"],
                "short_term_activities": len(
                    self.memory_manager.get_short_term_memory()
                )
            }

        except Exception as error:

            self.record_activity(
                "system",
                f"Research failed: {error}"
            )

            raise