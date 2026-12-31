from app.agents.react_engine import ReActEngine
from app.memory.memory_manager import MemoryManager


def main():

    print("=" * 60)
    print("REACT + THREE-LAYER MEMORY INTEGRATION")
    print("=" * 60)

    ticker = input(
        "\nEnter Stock Symbol: "
    ).strip().upper()

    query = input(
        "Enter Research Question: "
    ).strip()

    if not ticker or not query:
        print("Ticker and research question are required.")
        return

    try:

        memory = MemoryManager()

        memory.clear_short_term_memory()

        memory.add_short_term_memory(
            role="user",
            content=query
        )

        print("\nInitializing ReAct Engine...")

        engine = ReActEngine(
            ticker=ticker,
            max_steps=6
        )

        result = engine.run(query)

        answer = result["answer"]

        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError(
                "ReAct Engine returned an empty answer"
            )

        for item in result["execution_history"]:

            memory.add_short_term_memory(
                role="agent",
                content=(
                    f"Executed {item['tool']} "
                    f"with status {item['status']}"
                )
            )

        memory.add_short_term_memory(
            role="agent",
            content="Research answer generated successfully"
        )

        print("\nSaving research to memory...")

        summary = (
            f"ReAct research completed for {ticker}. "
            f"Question: {query[:300]}. "
            f"Executed {result['steps_executed']} tools."
        )

        save_result = memory.save_research_session(
            ticker=ticker,
            report=answer,
            summary=summary
        )

        report_id = save_result[
            "semantic_memory"
        ]["report_id"]

        episode_id = save_result[
            "episodic_memory"
        ]["episode_id"]

        print("\n" + "=" * 60)
        print("RESEARCH ANSWER")
        print("=" * 60)

        print(answer)

        print("\n" + "=" * 60)
        print("MEMORY INTEGRATION RESULTS")
        print("=" * 60)

        print("Report ID:", report_id)

        print("Episode ID:", episode_id)

        print(
            "Short-Term Activities:",
            len(memory.get_short_term_memory())
        )

        print(
            "Total Research Episodes:",
            len(memory.get_episodes(ticker))
        )

        print(
            "Total Semantic Reports:",
            memory.semantic_memory.get_total_reports()
        )

        print(
            "Tools Executed:",
            result["steps_executed"]
        )

        print("\n" + "=" * 60)
        print("INTEGRATION TEST COMPLETED")
        print("=" * 60)

    except Exception as error:

        print("\nINTEGRATION TEST FAILED!")

        print("Error:", error)


if __name__ == "__main__":
    main()