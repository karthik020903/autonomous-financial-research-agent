import yfinance as yf


COMPANIES = [
    "MSFT",
    "AAPL",
    "NVDA",
]


def inspect_company(ticker):

    print("\n" + "=" * 50)
    print("Company:", ticker)

    stock = yf.Ticker(ticker)

    income = stock.income_stmt
    balance = stock.balance_sheet

    print("\nAvailable Income Statement Periods:")

    if income.empty:
        print("No income statement available")
    else:
        for date in income.columns:
            print(date.date())

    print("\nAvailable Balance Sheet Periods:")

    if balance.empty:
        print("No balance sheet available")
    else:
        for date in balance.columns:
            print(date.date())


if __name__ == "__main__":

    for ticker in COMPANIES:

        try:
            inspect_company(ticker)

        except Exception as error:
            print(
                ticker,
                "failed:",
                error
            )