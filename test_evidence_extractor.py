from app.provenance.evidence_extractor import EvidenceExtractor


def main():

    extractor = EvidenceExtractor()

    sample_data = {
        "items": [
            {
                "title": "Sample financial news",
                "publisher": "Test Publisher",
                "url": "https://example.com/news/1",
                "published_at": "2026-01-01"
            },
            {
                "form": "10-Q",
                "filing_url": (
                    "https://www.sec.gov/Archives/"
                    "edgar/data/example"
                )
            }
        ]
    }

    evidence = extractor.extract(sample_data)

    print("=" * 60)
    print("EVIDENCE EXTRACTION TEST")
    print("=" * 60)

    for item in evidence:
        print(item)

    assert len(evidence) == 2

    assert evidence[0]["provider"] == "Test Publisher"

    assert evidence[0]["published_at"] == "2026-01-01"

    assert evidence[0]["verified"] is False

    assert evidence[1]["provider"] is None

    print("\nTEST 1: STRUCTURED EXTRACTION PASSED")

    invalid_data = {
        "url": "invalid-url"
    }

    assert extractor.extract(invalid_data) == []

    print("TEST 2: INVALID URL HANDLING PASSED")

    empty_data = {
        "message": "No source available"
    }

    assert extractor.extract(empty_data) == []

    print("TEST 3: MISSING SOURCE HANDLING PASSED")

    duplicate_data = {
        "items": [
            {"url": "https://example.com/report"},
            {"url": "https://example.com/report"}
        ]
    }

    assert len(extractor.extract(duplicate_data)) == 1

    print("TEST 4: DUPLICATE HANDLING PASSED")

    nested_data = {
        "results": {
            "articles": [
                {
                    "link": "https://example.com/article",
                    "publisher": "Example Publisher"
                }
            ]
        }
    }

    assert len(extractor.extract(nested_data)) == 1

    print("TEST 5: NESTED DATA HANDLING PASSED")

    print("\nALL EVIDENCE EXTRACTION TESTS PASSED!")


if __name__ == "__main__":
    main()