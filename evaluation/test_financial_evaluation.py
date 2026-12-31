import unittest

from app.validation.cross_source_validator import (
    CrossSourceValidator
)


class FinancialEvaluationTests(unittest.TestCase):

    def setUp(self):

        self.validator = CrossSourceValidator()

        self.sec_record = {
            "metric": "revenue",
            "value": "1000000000",
            "unit": "USD",
            "period_start": "2025-07-01",
            "period_end": "2026-06-30",
            "source": "SEC EDGAR XBRL",
            "source_url": "https://data.sec.gov/example"
        }

        self.yahoo_record = {
            "metric": "revenue",
            "value": "1000000000",
            "unit": "USD",
            "period_start": "2025-07-01",
            "period_end": "2026-06-30",
            "source": "Yahoo Finance",
            "source_url": "https://finance.yahoo.com/example"
        }

    def test_matching_values(self):

        result = self.validator.compare(
            self.sec_record,
            self.yahoo_record
        )

        self.assertEqual(
            result["status"],
            "matched"
        )

    def test_conflicting_values(self):

        other = self.yahoo_record.copy()

        other["value"] = "1500000000"

        result = self.validator.compare(
            self.sec_record,
            other
        )

        self.assertEqual(
            result["status"],
            "conflict"
        )

    def test_different_reporting_period(self):

        other = self.yahoo_record.copy()

        other["period_end"] = "2025-06-30"

        result = self.validator.compare(
            self.sec_record,
            other
        )

        self.assertEqual(
            result["status"],
            "not_comparable"
        )

    def test_different_currency(self):

        other = self.yahoo_record.copy()

        other["unit"] = "INR"

        result = self.validator.compare(
            self.sec_record,
            other
        )

        self.assertEqual(
            result["status"],
            "not_comparable"
        )

    def test_missing_value(self):

        other = self.yahoo_record.copy()

        other["value"] = None

        result = self.validator.compare(
            self.sec_record,
            other
        )

        self.assertEqual(
            result["status"],
            "insufficient_information"
        )

    def test_invalid_numeric_value(self):

        other = self.yahoo_record.copy()

        other["value"] = "invalid"

        result = self.validator.compare(
            self.sec_record,
            other
        )

        self.assertEqual(
            result["status"],
            "insufficient_information"
        )

    def test_same_source(self):

        other = self.sec_record.copy()

        result = self.validator.compare(
            self.sec_record,
            other
        )

        self.assertEqual(
            result["status"],
            "not_independent"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)