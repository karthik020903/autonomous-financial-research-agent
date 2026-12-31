from app.agents.gemini_analyzer import GeminiAnalyzer


def main():

    print("=" * 60)
    print("GEMINI API CONNECTION TEST")
    print("=" * 60)

    try:
        analyzer = GeminiAnalyzer()

        prompt = """
        Explain NVIDIA Corporation in five simple points.

        Include:
        1. Company overview
        2. Main products
        3. AI industry involvement
        4. Business opportunities
        5. Business risks
        """

        response = analyzer.generate_report(prompt)

        print("\n=== GEMINI RESPONSE ===\n")

        print(response)

        print("\nGEMINI API TEST SUCCESSFUL!")

    except Exception as error:
        print("\nGEMINI API TEST FAILED!")
        print("Error:", error)


if __name__ == "__main__":
    main()