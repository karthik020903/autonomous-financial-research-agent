from pprint import pprint

from app.tools.financial_tool import FinancialTool
from app.validation.financial_validator import FinancialValidator


def main():

    print("=" * 60)
    print("FINANCIAL DATA VALIDATION TEST")
    print("=" * 60)

    ticker = input(
        "\nEnter Stock Symbol: "
    ).strip().upper()

    if not ticker:
        print("Stock symbol is required.")
        return

    try:

        financial_tool = FinancialTool(ticker)
        validator = FinancialValidator(ticker)

        print("\nTEST 1: RETRIEVE FINANCIAL DATA")

        financial_data = (
            financial_tool.get_financial_metrics()
        )

        pprint(financial_data)

        print("\nTEST 2: VALIDATE FINANCIAL DATA")

        result = validator.validate(financial_data)

        pprint(result)

        print("\nTEST 3: VERIFY VALIDATION RESULTS")

        assert result["ticker"] == ticker

        assert result["status"] in [
            "valid",
            "partial",
            "invalid"
        ]

        assert len(result["validated_metrics"]) == 5

        print("Financial data structure: PASSED")

        print(
            "Validation status:",
            result["status"]
        )

        print("\nTEST 4: INVALID DATA HANDLING")

        invalid_data = {
            "revenue": "invalid",
            "net_income": None,
            "eps": float("nan"),
            "pe_ratio": -15,
            "forward_pe": 20
        }

        invalid_result = validator.validate(
            invalid_data
        )

        pprint(invalid_result)

        assert invalid_result["status"] == "invalid"

        assert len(invalid_result["errors"]) == 3

        print("\nInvalid data handling: PASSED")

        print("\n" + "=" * 60)

        print("FINANCIAL VALIDATION TEST COMPLETED")

        print("=" * 60)

    except Exception as error:

        print("\nFINANCIAL VALIDATION TEST FAILED!")

        print("Error:", error)
        raise


if __name__ == "__main__":
    main()