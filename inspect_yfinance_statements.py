import yfinance as yf


def main():

    ticker = "MSFT"

    stock = yf.Ticker(ticker)

    print("=" * 60)
    print("YAHOO FINANCE STATEMENT INSPECTION")
    print("=" * 60)

    print("\nANNUAL INCOME STATEMENT")

    income = stock.income_stmt

    print("\nAvailable Reporting Dates:")
    print(list(income.columns))

    print("\nAvailable Income Statement Fields:")
    print(list(income.index))

    print("\nRevenue Candidates:")

    for field in (
        "Total Revenue",
        "Operating Revenue"
    ):

        if field in income.index:
            print(
                field,
                income.loc[field].to_dict()
            )

    print("\nNet Income Candidates:")

    for field in (
        "Net Income",
        "Net Income Common Stockholders"
    ):

        if field in income.index:
            print(
                field,
                income.loc[field].to_dict()
            )

    print("\nANNUAL BALANCE SHEET")

    balance = stock.balance_sheet

    print("\nAvailable Reporting Dates:")
    print(list(balance.columns))

    print("\nAvailable Balance Sheet Fields:")
    print(list(balance.index))

    for field in (
        "Total Assets",
        "Total Liabilities Net Minority Interest",
        "Stockholders Equity"
    ):

        if field in balance.index:
            print(
                "\n",
                field,
                balance.loc[field].to_dict()
            )

    print("\nYAHOO FINANCE INSPECTION COMPLETED!")


if __name__ == "__main__":
    main()