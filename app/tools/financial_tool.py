import pandas as pd
import yfinance as yf

from app.resilience.retry_handler import (
    retry_api_call
)

from app.validation.period_alignment import (
    find_nearest_reporting_period
)


class FinancialTool:

    def __init__(self, ticker):

        self.ticker = ticker.upper().strip()

        self.stock = yf.Ticker(
            self.ticker
        )

    # ==========================================
    # YAHOO FINANCE RETRY HANDLER
    # ==========================================

    @retry_api_call(
        max_attempts=3,
        base_delay=1,
        max_delay=8,
        jitter=True
    )
    def fetch_yahoo_data(self, attribute):

        return getattr(
            self.stock,
            attribute
        )

    # ==========================================
    # COMPANY INFORMATION
    # ==========================================

    def get_company_info(self):

        info = self.fetch_yahoo_data(
            "info"
        )

        return {
            "ticker": self.ticker,
            "company_name": info.get("longName"),
            "sector": info.get("sector"),
            "industry": info.get("industry"),
            "country": info.get("country"),
            "website": info.get("website")
        }

    # ==========================================
    # STOCK PRICE
    # ==========================================

    def get_stock_price(self):

        info = self.fetch_yahoo_data(
            "info"
        )

        return {
            "current_price": info.get("currentPrice"),
            "market_cap": info.get("marketCap"),
            "currency": info.get("currency")
        }

    # ==========================================
    # BUSINESS SUMMARY
    # ==========================================

    def get_business_summary(self):

        info = self.fetch_yahoo_data(
            "info"
        )

        return {
            "business_summary": info.get(
                "longBusinessSummary"
            )
        }

    # ==========================================
    # FINANCIAL METRICS
    # ==========================================

    def get_financial_metrics(self):

        info = self.fetch_yahoo_data(
            "info"
        )

        return {
            "revenue": info.get("totalRevenue"),
            "net_income": info.get(
                "netIncomeToCommon"
            ),
            "eps": info.get("trailingEps"),
            "pe_ratio": info.get("trailingPE"),
            "forward_pe": info.get("forwardPE")
        }

    # ==========================================
    # ANNUAL FINANCIAL RECORDS
    # ==========================================

    def get_annual_financial_records(
        self,
        period_end="2026-06-30",
        period_start="2025-07-01"
    ):

        income = self.fetch_yahoo_data(
            "income_stmt"
        )

        balance = self.fetch_yahoo_data(
            "balance_sheet"
        )

        target_date = pd.Timestamp(
            period_end
        )

        # Find nearby Yahoo reporting dates.
        # These are candidate alignments, not proof
        # that the reporting periods are equivalent.

        income_date = find_nearest_reporting_period(
            income.columns,
            target_date,
            tolerance_days=7
        )

        balance_date = find_nearest_reporting_period(
            balance.columns,
            target_date,
            tolerance_days=7
        )

        records = []

        mappings = [
            (
                income,
                "Operating Revenue",
                "revenue",
                period_start
            ),
            (
                income,
                "Net Income",
                "net_income",
                period_start
            ),
            (
                balance,
                "Total Assets",
                "assets",
                None
            ),
            (
                balance,
                "Total Liabilities Net Minority Interest",
                "liabilities",
                None
            ),
            (
                balance,
                "Stockholders Equity",
                "equity",
                None
            )
        ]

        for dataframe, field, metric, start in mappings:

            if dataframe.empty:
                continue

            if field not in dataframe.index:
                continue

            actual_date = (
                income_date
                if metric in (
                    "revenue",
                    "net_income"
                )
                else balance_date
            )

            if actual_date is None:
                continue

            if actual_date not in dataframe.columns:
                continue

            value = dataframe.loc[
                field,
                actual_date
            ]

            if pd.isna(value):
                continue

            alignment_days = abs(
                (actual_date - target_date).days
            )

            records.append({
                "metric": metric,
                "value": str(int(value)),
                "unit": "USD",
                "period_start": start,
"period_end": actual_date.strftime("%Y-%m-%d"),
"requested_period_end": period_end,
"actual_provider_period_end": actual_date.strftime("%Y-%m-%d"),
"period_alignment_days": alignment_days,
                "period_alignment_days": (
                    alignment_days
                ),
                "source": "Yahoo Finance",
                "source_url": (
                    "https://finance.yahoo.com/quote/"
                    f"{self.ticker}/financials/"
                )
            })

        return {
            "provider": "Yahoo Finance",
            "ticker": self.ticker,
            "reporting_period": period_end,
            "metrics": records
        }

    # ==========================================
    # MARKET METRICS
    # ==========================================

    def get_market_metrics(self):

        info = self.fetch_yahoo_data(
            "info"
        )

        return {
            "52_week_high": info.get(
                "fiftyTwoWeekHigh"
            ),
            "52_week_low": info.get(
                "fiftyTwoWeekLow"
            ),
            "beta": info.get("beta"),
            "volume": info.get("volume"),
            "average_volume": info.get(
                "averageVolume"
            )
        }

    # ==========================================
    # COMPLETE COMPANY PROFILE
    # ==========================================

    def get_complete_profile(self):

        return {
            "company_info": (
                self.get_company_info()
            ),
            "stock_info": (
                self.get_stock_price()
            ),
            "financial_metrics": (
                self.get_financial_metrics()
            ),
            "market_metrics": (
                self.get_market_metrics()
            ),
            "business_summary": (
                self.get_business_summary()
            )
        }