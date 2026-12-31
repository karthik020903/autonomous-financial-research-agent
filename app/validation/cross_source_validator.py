from decimal import Decimal, InvalidOperation


class CrossSourceValidator:

    def __init__(self, tolerance=Decimal("0.01")):

        self.tolerance = Decimal(str(tolerance))

        if not 0 <= self.tolerance < 1:
            raise ValueError(
                "Tolerance must be between 0 and 1"
            )

    def parse_value(self, value):

        if isinstance(value, bool):
            raise ValueError("Boolean is not a number")

        if value is None:
            raise ValueError("Missing numeric value")

        try:
            number = Decimal(str(value))
        except (InvalidOperation, ValueError, TypeError):
            raise ValueError("Invalid numeric value")

        if not number.is_finite():
            raise ValueError("Non-finite numeric value")

        return number

    def compare(self, first, second):

        """
        Expected input:

        {
            "metric": "revenue",
            "value": "1000000",
            "unit": "USD",
            "period_start": "2025-07-01",
            "period_end": "2026-06-30",
            "source": "Provider name",
            "source_url": "https://..."
        }
        """

        required_fields = (
            "metric",
            "value",
            "unit",
            "period_end",
            "source",
            "source_url"
        )

        for record in (first, second):

            for field in required_fields:

                if record.get(field) is None:
                    return {
                        "status": "insufficient_information",
                        "reason": f"Missing {field}"
                    }

        if first["metric"] != second["metric"]:

            return {
                "status": "not_comparable",
                "reason": "Different financial metrics"
            }

        if first["unit"] != second["unit"]:

            return {
                "status": "not_comparable",
                "reason": "Different units or currencies"
            }

        if first["period_end"] != second["period_end"]:

            return {
                "status": "not_comparable",
                "reason": "Different reporting periods"
            }

        # Duration metrics must cover identical intervals.
        if first.get("period_start") != second.get(
            "period_start"
        ):

            return {
                "status": "not_comparable",
                "reason": "Different reporting intervals"
            }

        if (
            first["source"] == second["source"]
            or first["source_url"] == second["source_url"]
        ):

            return {
                "status": "not_independent",
                "reason": (
                    "Both values have the same provider "
                    "or source URL"
                )
            }

        try:

            value1 = self.parse_value(first["value"])
            value2 = self.parse_value(second["value"])

        except ValueError as error:

            return {
                "status": "insufficient_information",
                "reason": str(error)
            }

        difference = abs(value1 - value2)

        denominator = max(
            abs(value1),
            abs(value2)
        )

        if denominator == 0:
            relative_difference = Decimal("0")
        else:
               relative_difference = difference / denominator

        matched = relative_difference <= self.tolerance

        return {
            "metric": first["metric"],
            "status": (
                "matched" if matched else "conflict"
            ),
            "value_source_1": str(value1),
            "value_source_2": str(value2),
            "source_1": first["source"],
            "source_2": second["source"],
            "source_url_1": first["source_url"],
            "source_url_2": second["source_url"],
            "unit": first["unit"],
            "period_start": first.get("period_start"),
            "period_end": first["period_end"],
            "absolute_difference": str(difference),
            "relative_difference_pct": str(
                relative_difference * 100
            ),
            "tolerance_pct": str(
                self.tolerance * 100
            ),
            "cross_source_verified": matched
        }

    def verify_records(self, records):

        results = []

        for index, first in enumerate(records):

            for second in records[index + 1:]:

                if first.get("metric") != second.get(
                    "metric"
                ):
                    continue

                results.append(
                    self.compare(first, second)
                )

        matched = sum(
            item["status"] == "matched"
            for item in results
        )

        conflicts = sum(
            item["status"] == "conflict"
            for item in results
        )

        return {
            "status": (
                "conflicts_detected"
                if conflicts
                else "completed"
            ),
            "comparisons": len(results),
            "matched": matched,
            "conflicts": conflicts,
            "results": results
        }