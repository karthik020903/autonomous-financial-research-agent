from app.agents.react_engine import ReActEngine


def main():

    print("=" * 60)
    print("REACT REASONING ENGINE TEST")
    print("=" * 60)

    ticker = input(
        "\nEnter Stock Symbol: "
    ).strip().upper()

    query = input(
        "Enter Research Question: "
    ).strip()

    try:

        engine = ReActEngine(
            ticker=ticker,
            max_steps=6
        )

        result = engine.run(query)

        print("\n" + "=" * 60)

        print("FINAL RESEARCH ANSWER")

        print("=" * 60)

        print(result["answer"])

        print("\n" + "=" * 60)

        print("TOOL EXECUTION HISTORY")

        print("=" * 60)

        for item in result["execution_history"]:

            print(
                f"Step {item['step']}: "
                f"{item['tool']} "
                f"[{item['status']}]"
            )

        print("\nTotal Tools Executed:")

        print(result["steps_executed"])

        print("\n" + "=" * 60)

        print("REACT ENGINE TEST COMPLETED")

        print("=" * 60)

    except Exception as error:

        print("\nREACT ENGINE TEST FAILED!")

        print("Error:", error)


if __name__ == "__main__":
    main()