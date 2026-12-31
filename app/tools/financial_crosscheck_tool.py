from app.validation.cross_source_validator import CrossSourceValidator
from app.tools.sec_xbrl_tool import SECXBRLTool
from app.tools.sec_edgar_tool import SECEdgarTool
from app.tools.financial_tool import FinancialTool


class FinancialCrosscheckTool:

    METRIC_ALIASES = {
        "equity": "equity",
        "revenue": "revenue",
        "totalrevenue": "revenue",
        "revenues": "revenue",
        "revenuefromcontractwithcustomerexcludingassessedtax": "revenue",
        "netincome": "net_income",
        "netincomeloss": "net_income",
        "assets": "assets",
        "totalassets": "assets",
        "liabilities": "liabilities",
        "totalliabilities": "liabilities",
        "stockholdersequity": "equity",
        "totalequity": "equity"
    }

    def __init__(
        self,
        ticker,
        registry=None,
        sec_tool=None
    ):

        self.ticker = ticker.upper().strip()
        self.registry = registry

        if sec_tool is not None:

            self.sec_tool = sec_tool

        else:

            edgar = SECEdgarTool()

            company = edgar.get_company_cik(
                self.ticker
            )

            self.sec_tool = SECXBRLTool(
                cik=company["cik"]
            )

        self.validator = CrossSourceValidator()

    def canonical_metric(self, name):

        normalized = "".join(
            char.lower()
            for char in str(name)
            if char.isalnum()
        )

        return self.METRIC_ALIASES.get(
            normalized
        )

    def normalize_records(self, data):

        if isinstance(data, dict):
            records = data.get("metrics", [])

        elif isinstance(data, list):
            records = data

        else:
            records = []

        if isinstance(records, dict):
            records = list(records.values())

        if not isinstance(records, list):
            return []

        normalized = []

        for record in records:

            if not isinstance(record, dict):
                continue

            metric = self.canonical_metric(
                record.get("metric")
            )

            if metric is None:
                continue

            required = (
                "value",
                "unit",
                "period_end",
                "source",
                "source_url"
            )

            if any(
                record.get(field) is None
                for field in required
            ):
                continue

            if record["unit"] != "USD":
                continue

            if metric in (
                "revenue",
                "net_income"
            ):

                if not record.get("period_start"):
                    continue

            normalized.append({
    "metric": metric,
    "value": record["value"],
    "unit": record["unit"],
    "period_start": record.get("period_start"),
    "period_end": record["period_end"],
    "source": record["source"],
    "source_url": record["source_url"],
    "requested_period_end": record.get(
        "requested_period_end"
    ),
    "actual_provider_period_end": record.get(
        "actual_provider_period_end"
    ),
    "period_alignment_days": record.get(
        "period_alignment_days", 0
    )
})

        return normalized

    def get_reporting_period(self):

        periods = {
            "MSFT": (
                "2025-07-01",
                "2026-06-30"
            ),
            "AAPL": (
                "2024-09-29",
                "2025-09-27"
            ),
            "NVDA": (
                "2025-01-27",
                "2026-01-25"
            )
        }

        return periods.get(
            self.ticker,
            (None, None)
        )

    def analyze(
        self,
        period_start=None,
        period_end=None
    ):

        print(
            "\nFinancial Cross-Source Verification"
        )

        if not period_start or not period_end:

            default_start, default_end = (
                self.get_reporting_period()
            )

            period_start = (
                period_start or default_start
            )

            period_end = (
                period_end or default_end
            )

        if not period_start or not period_end:

            return {
                "ticker": self.ticker,
                "tool": "financial_crosscheck",
                "status": "insufficient_evidence",
                "error": (
                    "Reporting period not configured "
                    "for this company"
                ),
                "matched_count": 0,
                "conflict_count": 0,
                "unresolved_count": 0,
                "comparisons": [],
                "cross_source_verified": False
            }

        # =====================================
        # SEC XBRL DATA
        # =====================================

        sec_result = (
            self.sec_tool.get_financial_metrics(
                period_start=period_start,
                period_end=period_end,
                form="10-K"
            )
        )

        sec_records = self.normalize_records(
            sec_result
        )

        # =====================================
        # YAHOO FINANCE DATA
        # =====================================

        financial_status = "unavailable"
        financial_records = []
        financial_error = None

        try:

            financial_tool = FinancialTool(
                self.ticker
            )

            financial_data = (
                financial_tool.get_annual_financial_records(
                    period_start=period_start,
                    period_end=period_end
                )
            )

            financial_records = self.normalize_records(
                financial_data
            )

            financial_status = (
                "success"
                if financial_records
                else "no_comparable_records"
            )

        except Exception as error:

            financial_status = "error"

            financial_error = (
                f"{type(error).__name__}: {error}"
            )

            print(
                "\nYahoo Finance Retrieval Failed"
            )

            print(
                "Error:",
                financial_error
            )

        # =====================================
        # DIAGNOSTICS
        # =====================================

        print(
            "\nFINANCIAL CROSSCHECK DIAGNOSTICS"
        )

        print(
            "SEC Records:",
            len(sec_records)
        )

        print(
            "Yahoo Status:",
            financial_status
        )

        print(
            "Yahoo Records:",
            len(financial_records)
        )

        print(
            "Yahoo Metrics:",
            [
                record["metric"]
                for record in financial_records
            ]
        )

        # =====================================
        # FINANCIAL COMPARISON
        # =====================================

        comparison_results = []

        for first in sec_records:

            for second in financial_records:

                if first["metric"] != second["metric"]:
                    continue

                sec_start = first.get("period_start")
                sec_end = first.get("period_end")

                yahoo_start = second.get("period_start")
                yahoo_end = second.get("period_end")

                # Preserve mismatched periods as unresolved comparisons.
                if (
                    sec_start != yahoo_start
                    or sec_end != yahoo_end
                ):

                    comparison_results.append({
                        "metric": first["metric"],
                        "status": "not_comparable",
                        "reason": (
                            "SEC and Yahoo Finance reporting periods differ"
                        ),
                        "value_source_1": first["value"],
                        "value_source_2": second["value"],
                        "relative_difference_pct": None,
                        "sec_period_start": sec_start,
                        "sec_period_end": sec_end,
                        "yahoo_period_start": yahoo_start,
                        "yahoo_period_end": yahoo_end
                    })

                    continue

                comparison = self.validator.compare(
                    first,
                    second
                )

                comparison_results.append(
                    comparison
                )
        # =====================================
        # CLASSIFY RESULTS
        # =====================================

        matched = [
            record
            for record in comparison_results
            if record["status"] == "matched"
        ]

        conflicts = [
            record
            for record in comparison_results
            if record["status"] == "conflict"
        ]

        unresolved = [
            record
            for record in comparison_results
            if record["status"] not in (
                "matched",
                "conflict"
            )
        ]

        matched_metrics = {
            record["metric"]
            for record in matched
        }

        sec_metrics = {
            record["metric"]
            for record in sec_records
        }

        all_sec_metrics_matched = (
            bool(sec_metrics)
            and sec_metrics.issubset(
                matched_metrics
            )
            and not conflicts
            and not unresolved
        )

        # =====================================
        # VERIFICATION STATUS
        # =====================================

        if conflicts:

            status = "conflicts_detected"

        elif all_sec_metrics_matched:

            status = "matched"

        elif matched:

            status = "partially_verified"

        else:

            status = "insufficient_evidence"

        # =====================================
        # SUMMARY
        # =====================================

        print(
            "\nCROSS-SOURCE VERIFICATION SUMMARY"
        )

        print(
            "SEC Records:",
            len(sec_records)
        )

        print(
            "Yahoo Records:",
            len(financial_records)
        )

        print(
            "Comparisons:",
            len(comparison_results)
        )

        print(
            "Matched:",
            len(matched)
        )

        print(
            "Conflicts:",
            len(conflicts)
        )

        print(
            "Unresolved:",
            len(unresolved)
        )

        print(
            "Status:",
            status
        )

        return {
            "ticker": self.ticker,
            "tool": "financial_crosscheck",
            "provider": "SEC EDGAR XBRL",
            "source_url": sec_result.get(
                "source_url"
            ),
            "status": status,
            "financial_provider": "Yahoo Finance",
            "financial_provider_status": (
                financial_status
            ),
            "financial_provider_error": (
                financial_error
            ),
            "reporting_period": period_end,
            "sec_record_count": len(
                sec_records
            ),
            "external_record_count": len(
                financial_records
            ),
            "comparison_count": len(
                comparison_results
            ),
            "matched_count": len(matched),
            "conflict_count": len(conflicts),
            "unresolved_count": len(
                unresolved
            ),
            "sec_metrics": sec_records,
            "external_metrics": (
                financial_records
            ),
            "comparisons": comparison_results,
            "cross_source_verified": (
                all_sec_metrics_matched
            ),
            "limitations": [
                "Only explicitly normalized records are compared.",
                "Reporting periods and units must match.",
                "Missing evidence is not treated as verification.",
                "Matching values do not prove source independence.",
                "Verification covers available SEC metrics only."
            ]
        }