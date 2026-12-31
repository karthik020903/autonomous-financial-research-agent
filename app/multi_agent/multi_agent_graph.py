from langgraph.graph import StateGraph, START, END

from app.multi_agent.agent_state import MultiAgentState
from app.multi_agent.specialist_agents import SpecialistAgents
from app.multi_agent.evidence_agent import EvidenceVerificationAgent
from app.multi_agent.synthesis_agent import ReportSynthesisAgent
from app.multi_agent.memory_adapter import MultiAgentMemoryAdapter
from app.multi_agent.checkpoint_manager import CheckpointManager


class MultiAgentResearchGraph:

    def __init__(
        self,
        ticker,
        gemini_client=None
    ):

        self.ticker = ticker.upper().strip()

        if not self.ticker:
            raise ValueError("Stock ticker is required")

        # Initialize specialist agents
        self.specialists = SpecialistAgents(
            self.ticker
        )

        # Initialize evidence verification
        self.evidence_agent = EvidenceVerificationAgent()

        # Initialize Gemini report synthesis
        self.synthesis_agent = ReportSynthesisAgent(
            gemini_client=gemini_client
        )

        # Initialize persistent research memory
        self.memory_adapter = MultiAgentMemoryAdapter()

        # Initialize persistent LangGraph checkpoints
        self.checkpoint_manager = CheckpointManager()

        # Build LangGraph workflow
        self.graph = self.build_graph()

    # ==================================================
    # FINANCIAL ANALYSIS AGENT
    # ==================================================

    def financial_node(self, state):

        print("\nMulti-Agent: Financial Analysis")

        result = self.specialists.financial_agent()

        return {
            "financial_result": result
        }

    # ==================================================
    # SEC FILING ANALYSIS AGENT
    # ==================================================

    def sec_node(self, state):

        print("\nMulti-Agent: SEC Filing Analysis")

        result = self.specialists.sec_agent()

        return {
            "sec_result": result
        }

    # ==================================================
    # MARKET NEWS RESEARCH AGENT
    # ==================================================

    def news_node(self, state):

        print("\nMulti-Agent: Market News Research")

        result = self.specialists.news_agent()

        return {
            "news_result": result
        }

    # ==================================================
    # EVIDENCE VERIFICATION AGENT
    # ==================================================

    def evidence_node(self, state):

        print("\nMulti-Agent: Evidence Verification")

        results = {
            "financial": state.get(
                "financial_result", {}
            ),
            "sec": state.get(
                "sec_result", {}
            ),
            "news": state.get(
                "news_result", {}
            )
        }

        evidence = self.evidence_agent.inspect(
            results
        )

        history = []

        for name, execution in results.items():

            history.append({
                "agent": name,
                "status": execution.get(
                    "status", "unknown"
                )
            })

        return {
            "evidence_result": evidence,
            "execution_history": history
        }

    # ==================================================
    # GEMINI REPORT SYNTHESIS AGENT
    # ==================================================

    def synthesis_node(self, state):

        print("\nMulti-Agent: Report Synthesis")

        report = self.synthesis_agent.generate(
            state
        )

        return {
            "final_report": report,
            "status": "synthesized"
        }

    # ==================================================
    # RESEARCH MEMORY AGENT
    # ==================================================

    def memory_node(self, state):

        print("\nMulti-Agent: Saving Research Memory")

        memory_result = self.memory_adapter.save(
            state
        )

        return {
            "memory_result": memory_result,
            "status": "completed"
        }

    # ==================================================
    # BUILD PARALLEL LANGGRAPH WORKFLOW
    # ==================================================

    def build_graph(self):

        workflow = StateGraph(
            MultiAgentState
        )

        # Register agent nodes
        workflow.add_node(
            "financial_agent",
            self.financial_node
        )

        workflow.add_node(
            "sec_agent",
            self.sec_node
        )

        workflow.add_node(
            "news_agent",
            self.news_node
        )

        workflow.add_node(
            "evidence_agent",
            self.evidence_node
        )

        workflow.add_node(
            "synthesis_agent",
            self.synthesis_node
        )

        workflow.add_node(
            "memory_agent",
            self.memory_node
        )

        # Execute research specialists in parallel
        workflow.add_edge(
            START,
            "financial_agent"
        )

        workflow.add_edge(
            START,
            "sec_agent"
        )

        workflow.add_edge(
            START,
            "news_agent"
        )

        # Wait for all research specialists
        workflow.add_edge(
            [
                "financial_agent",
                "sec_agent",
                "news_agent"
            ],
            "evidence_agent"
        )

        # Evidence verification to synthesis
        workflow.add_edge(
            "evidence_agent",
            "synthesis_agent"
        )

        # Save research report
        workflow.add_edge(
            "synthesis_agent",
            "memory_agent"
        )

        # Complete workflow
        workflow.add_edge(
            "memory_agent",
            END
        )

        # Enable persistent checkpointing
        return workflow.compile(
            checkpointer=(
                self.checkpoint_manager.get_checkpointer()
            )
        )

    # ==================================================
    # RUN NEW RESEARCH WORKFLOW
    # ==================================================

    def run(self, query, thread_id=None):

        if not query or not query.strip():
            raise ValueError("Research question is required")

        if thread_id is None:

            thread_id = (
                self.checkpoint_manager.new_thread_id()
            )

        config = self.checkpoint_manager.config(
            thread_id
        )

        # Prevent accidental reuse of an existing thread
        existing_state = self.graph.get_state(
            config
        )

        if existing_state.values:

            raise ValueError(
                "Thread already contains checkpointed state. "
                "Use resume() instead of run()."
            )

        initial_state = {
            "ticker": self.ticker,
            "query": query,
            "financial_result": {},
            "sec_result": {},
            "news_result": {},
            "evidence_result": {},
            "final_report": "",
            "execution_history": [],
            "memory_result": {},
            "status": "running"
        }

        result = self.graph.invoke(
            initial_state,
            config=config
        )

        return {
            **result,
            "thread_id": thread_id
        }

    # ==================================================
    # RETRIEVE CHECKPOINTED WORKFLOW STATE
    # ==================================================

    def get_workflow_state(self, thread_id):

        config = self.checkpoint_manager.config(
            thread_id
        )

        snapshot = self.graph.get_state(
            config
        )

        return {
            "thread_id": thread_id,
            "values": snapshot.values,
            "next": list(snapshot.next),
            "metadata": snapshot.metadata,
            "config": snapshot.config
        }

    # ==================================================
    # RESUME INTERRUPTED OR COMPLETED WORKFLOW
    # ==================================================

    def resume(self, thread_id):

        config = self.checkpoint_manager.config(
            thread_id
        )

        snapshot = self.graph.get_state(
            config
        )

        if not snapshot.values:

            raise ValueError(
                "No checkpoint exists for this thread"
            )

        # Completed workflow:
        # Return saved state without executing agents again.
        if not snapshot.next:

            print(
                "\nWorkflow already completed. "
                "Returning saved state."
            )

            return {
                **snapshot.values,
                "thread_id": thread_id
            }

        # Interrupted workflow:
        # Continue from the saved checkpoint.
        print(
            "\nResuming workflow:",
            thread_id
        )

        result = self.graph.invoke(
            None,
            config=config
        )

        return {
            **result,
            "thread_id": thread_id
        }

    # ==================================================
    # CLOSE CHECKPOINT DATABASE
    # ==================================================

    def close(self):

        self.checkpoint_manager.close()