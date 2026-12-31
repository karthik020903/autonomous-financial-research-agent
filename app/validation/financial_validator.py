from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation


class FinancialValidator:

    REQUIRED_METRICS = [
        "revenue",
        "net_income",
        "eps",
        "pe_ratio",
        "forward_pe"
    ]

    NON_NEGATIVE_METRICS = {
        "revenue",
        "pe_ratio",
        "forward_pe"
    }

    def __init__(self, ticker):
        self.ticker = ticker.strip().upper()

        if not self.ticker:
            raise ValueError("Ticker cannot be empty")

    def validate(self, financial_data):

        if not isinstance(financial_data, dict):
            raise TypeError(
                "Financial data must be a dictionary"
            )

        validated = {}
        warnings = []
        errors = []

        for metric in self.REQUIRED_METRICS:

            value = financial_data.get(metric)

            if value is None or value == "":
                validated[metric] = None
                warnings.append(
                    f"{metric}: missing value"
                )
                continue

            if isinstance(value, bool):
                validated[metric] = None
                errors.append(
                    f"{metric}: invalid numeric value"
                )
                continue

            try:
                number = Decimal(str(value))

                if not number.is_finite():
                    raise InvalidOperation

                if (
                    metric in self.NON_NEGATIVE_METRICS
                    and number < 0
                ):
                    raise ValueError(
                        "Value cannot be negative"
                    )

                validated[metric] = str(number)

            except (
                InvalidOperation,
                ValueError,
                TypeError
            ):
                validated[metric] = None
                errors.append(
                    f"{metric}: invalid numeric value"
                )

        reporting_period = financial_data.get(
            "reporting_period"
        )

        if not reporting_period:
            warnings.append(
                "Financial reporting period is unavailable"
            )

        return {
            "ticker": self.ticker,
            "source": "financial_tool",
            "retrieved_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "reporting_period": reporting_period,
            "validated_metrics": validated,
            "warnings": warnings,
            "errors": errors,
            "status": (
                "invalid"
                if errors
                else "partial"
                if warnings
                else "valid"
            )
        }