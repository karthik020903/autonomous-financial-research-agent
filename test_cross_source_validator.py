from app.validation.cross_source_validator import (
    CrossSourceValidator
)


def make_record(
    value,
    source,
    url,
    period_end="2026-06-30"
):

    return {
        "metric": "Revenues",
        "value": str(value),
        "unit": "USD",
        "period_start": "2025-07-01",
        "period_end": period_end,
        "source": source,
        "source_url": url
    }


def main():

    validator = CrossSourceValidator()

    print("=" * 60)
    print("FINANCIAL CROSS-SOURCE VERIFICATION TEST")
    print("=" * 60)

    first = make_record(
        1000000,
        "Provider A",
        "https://example.com/provider-a"
    )

    matching = make_record(
        1005000,
        "Provider B",
        "https://example.org/provider-b"
    )

    conflict = make_record(
        1200000,
        "Provider B",
        "https://example.org/provider-b"
    )

    print("\nTEST 1: MATCHING VALUES")

    result = validator.compare(
        first,
        matching
    )

    assert result["status"] == "matched"

    print("Matching values: PASSED")

    print("\nTEST 2: CONFLICT DETECTION")

    result = validator.compare(
        first,
        conflict
    )

    assert result["status"] == "conflict"

    print("Conflict detection: PASSED")

    print("\nTEST 3: PERIOD VALIDATION")

    different_period = make_record(
        1000000,
        "Provider B",
        "https://example.org/provider-b",
        period_end="2025-06-30"
    )

    result = validator.compare(
        first,
        different_period
    )

    assert result["status"] == "not_comparable"

    print("Reporting period detection: PASSED")

    print("\nTEST 4: SOURCE INDEPENDENCE")

    same_source = make_record(
        1000000,
        "Provider A",
        "https://example.com/provider-a"
    )

    result = validator.compare(
        first,
        same_source
    )

    assert result["status"] == "not_independent"

    print("Source independence: PASSED")

    print("\nTEST 5: INVALID VALUES")

    invalid = make_record(
        "invalid",
        "Provider B",
        "https://example.org/provider-b"
    )

    result = validator.compare(
        first,
        invalid
    )

    assert (
        result["status"]
        == "insufficient_information"
    )

    print("Invalid value handling: PASSED")

    print("\nTEST 6: MULTI-SOURCE SUMMARY")

    result = validator.verify_records([
        first,
        matching,
        conflict
    ])

    assert result["conflicts"] >= 1
    assert result["matched"] >= 1

    print("Multi-source verification: PASSED")

    print("\n" + "=" * 60)
    print("ALL CROSS-SOURCE VERIFICATION TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    main()