from datetime import datetime, timezone
from urllib.parse import urlparse


class SourceTracker:

    def __init__(self, ticker):

        self.ticker = ticker.strip().upper()

        if not self.ticker:
            raise ValueError("Stock ticker cannot be empty")

    def track(
        self,
        tool_name,
        data,
        provider=None,
        source_url=None,
        reporting_period=None,
        published_at=None
    ):

        if not tool_name or not isinstance(tool_name, str):
            raise ValueError("Valid tool name is required")

        if source_url:
            parsed = urlparse(source_url)

            if (
                parsed.scheme not in ("http", "https")
                or not parsed.hostname
            ):
                raise ValueError("Invalid source URL")

        warnings = []

        if not provider:
            warnings.append(
                "Original data provider is not identified"
            )

        if not source_url:
            warnings.append(
                "Direct source URL is unavailable"
            )

        if (
            tool_name == "financial_metrics"
            and not reporting_period
        ):
            warnings.append(
                "Financial reporting period is unavailable"
            )

        return {
            "ticker": self.ticker,
            "tool_name": tool_name,
            "provider": provider,
            "source_url": source_url,
            "collected_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "published_at": published_at,
            "reporting_period": reporting_period,
            "data": data,
            "provenance_status": (
                "complete"
                if not warnings
                else "incomplete"
            ),
            "warnings": warnings
        }