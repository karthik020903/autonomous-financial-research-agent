from app.tools.tool_registry import ToolRegistry


def main():

    print("=" * 60)
    print("TOOL REGISTRY TEST")
    print("=" * 60)

    ticker = input(
        "\nEnter Stock Symbol: "
    ).strip().upper()

    try:

        registry = ToolRegistry(ticker)

        # TEST 1: REGISTERED TOOLS

        print("\nTEST 1: AVAILABLE TOOLS")

        tools = registry.list_tools()

        for index, tool in enumerate(tools, start=1):

            print(
                f"\n{index}. {tool['name']}"
            )

            print(
                f"Description: {tool['description']}"
            )

        # TEST 2: EXECUTE ONE TOOL

        print("\n" + "=" * 60)
        print("TEST 2: SINGLE TOOL EXECUTION")
        print("=" * 60)

        result = registry.execute_tool(
            "company_information"
        )

        print(result)

        # TEST 3: EXECUTE MULTIPLE TOOLS

        print("\n" + "=" * 60)
        print("TEST 3: MULTIPLE TOOL EXECUTION")
        print("=" * 60)

        selected_tools = [
            "stock_price",
            "financial_metrics",
            "market_metrics"
        ]

        results = registry.execute_multiple_tools(
            selected_tools
        )

        for name, result in results.items():

            print("\n" + "-" * 50)

            print("TOOL:", name)

            print("STATUS:", result["status"])

            if result["status"] == "success":

                print("RESULT:", result["result"])

            else:

                print("ERROR:", result["error"])

        # TEST 4: INVALID TOOL

        print("\n" + "=" * 60)
        print("TEST 4: INVALID TOOL HANDLING")
        print("=" * 60)

        invalid_result = registry.execute_tool(
            "unknown_tool"
        )

        print(invalid_result)

        print("\n" + "=" * 60)
        print("TOOL REGISTRY TEST COMPLETED")
        print("=" * 60)

    except Exception as error:

        print("\nTOOL REGISTRY TEST FAILED!")

        print("Error:", error)


if __name__ == "__main__":
    main()