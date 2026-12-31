import json

from app.tools.tool_registry import ToolRegistry


def main():

    print("=" * 60)
    print("FINANCIAL METRICS STRUCTURE INSPECTION")
    print("=" * 60)

    registry = ToolRegistry("MSFT")

    result = registry.execute_tool(
        "financial_metrics"
    )

    print("\nExecution Status:")
    print(result.get("status"))

    print("\nFinancial Metrics Output:")

    print(
        json.dumps(
            result,
            indent=4,
            default=str
        )
    )

    with open(
        "financial_metrics_structure.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            result,
            file,
            indent=4,
            default=str
        )

    print("\nFINANCIAL METRICS INSPECTION COMPLETED!")


if __name__ == "__main__":
    main()