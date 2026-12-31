from app.memory.memory_manager import MemoryManager


def main():

    print("=" * 60)
    print("THREE-LAYER MEMORY SYSTEM TEST")
    print("=" * 60)

    try:

        manager = MemoryManager()

        # --------------------------------
        # TEST 1: SHORT-TERM MEMORY
        # --------------------------------

        print("\nTEST 1: SHORT-TERM MEMORY")

        manager.add_short_term_memory(
            role="user",
            content="Analyze Microsoft"
        )

        manager.add_short_term_memory(
            role="agent",
            content="Collecting financial information"
        )

        print(manager.get_short_term_memory())

        # --------------------------------
        # TEST 2: EPISODIC MEMORY
        # --------------------------------

        print("\nTEST 2: EPISODIC MEMORY")

        episode = manager.save_episode(
            ticker="MSFT",
            summary="Microsoft research session completed"
        )

        print(episode)

        print("\nStored Microsoft Episodes:")

        print(manager.get_episodes("MSFT"))

        # --------------------------------
        # TEST 3: SEMANTIC MEMORY
        # --------------------------------

        print("\nTEST 3: SEMANTIC MEMORY")

        sample_report = """
        Microsoft develops enterprise software,
        cloud computing platforms, and AI services.

        Azure represents an important cloud platform.

        Business opportunities include enterprise AI
        and cloud infrastructure.

        Potential risks include competition,
        cybersecurity threats, and regulatory changes.

        This is a sample report for testing.
        """

        result = manager.save_semantic_memory(
            ticker="MSFT",
            report=sample_report
        )

        print("\nSemantic Storage Result:")

        print(result)

        search_results = manager.search_semantic_memory(
            query="What are Microsoft's business risks?",
            ticker="MSFT",
            limit=2
        )

        print("\nSemantic Search Results:")

        for item in search_results:

            print("\nTicker:", item["metadata"]["ticker"])

            print("Distance:", item["distance"])

            print("Report:", item["report"])

        # --------------------------------
        # TEST 4: CLEAR SHORT-TERM MEMORY
        # --------------------------------

        print("\nTEST 4: CLEAR SHORT-TERM MEMORY")

        manager.clear_short_term_memory()

        print(manager.get_short_term_memory())

        print("\nALL MEMORY TESTS COMPLETED!")

    except Exception as error:

        print("\nMEMORY TEST FAILED!")

        print("Error:", error)


if __name__ == "__main__":
    main()