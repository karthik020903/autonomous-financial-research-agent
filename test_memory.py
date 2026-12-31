from app.memory.chroma_memory import ChromaMemory


def main():

    print("=" * 60)
    print("CHROMADB MEMORY TEST")
    print("=" * 60)

    try:

        memory = ChromaMemory()

        sample_report = """
        NVIDIA Financial Research Report

        NVIDIA operates in the semiconductor industry.

        The company develops GPUs and AI computing platforms.

        Business opportunities include AI infrastructure,
        data centers, and enterprise computing.

        Potential risks include competition,
        supply chain constraints, and regulations.

        This is a sample report used to test
        the memory storage and retrieval system.
        """

        print("\nSaving sample research report...")

        result = memory.save_report(
            ticker="NVDA",
            report=sample_report
        )

        print("\nSAVE RESULT:")
        print(result)

        print("\nSearching previous research...")

        search_results = memory.search_reports(
            query="What are NVIDIA's business risks?",
            limit=3,
            ticker="NVDA"
        )

        print("\nSEARCH RESULTS:")

        for index, item in enumerate(
            search_results,
            start=1
        ):

            print("\n" + "-" * 50)

            print("Result:", index)

            print(
                "Ticker:",
                item["metadata"]["ticker"]
            )

            print(
                "Timestamp:",
                item["metadata"]["timestamp"]
            )

            print(
                "Distance:",
                item["distance"]
            )

            print("\nReport:")
            print(item["report"])

        print("\nTOTAL STORED REPORTS:")

        print(memory.get_total_reports())

        print("\nCHROMADB MEMORY TEST SUCCESSFUL!")

    except Exception as error:

        print("\nCHROMADB MEMORY TEST FAILED!")

        print("Error:", error)


if __name__ == "__main__":
    main()