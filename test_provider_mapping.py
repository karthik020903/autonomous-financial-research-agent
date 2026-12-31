from app.provenance.evidence_extractor import EvidenceExtractor


def main():

    extractor = EvidenceExtractor()

    print("=" * 60)
    print("PROVIDER MAPPING AND EVIDENCE TEST")
    print("=" * 60)

    sample_data = {
        "news": [
            {
                "title": "Example financial news",
                "publisher": "Example Financial Publisher",
                "url": "https://example.com/finance/article-1",
                "published_at": "2026-12-01"
            },
            {
                "title": "Second example article",
                "link": "https://example.org/market/article-2"
            }
        ],
        "filings": [
            {
                "form": "10-Q",
                "filing_url": (
                    "https://www.sec.gov/Archives/"
                    "edgar/data/1234567/example.htm"
                )
            }
        ]
    }

    print("\nTEST 1: EXTRACT EVIDENCE")

    evidence = extractor.extract(sample_data)

    for item in evidence:
        print(item)

    assert len(evidence) == 3

    print("Evidence extraction: PASSED")

    print("\nTEST 2: DOMAIN IDENTIFICATION")

    assert evidence[0]["domain"] == "example.com"

    assert evidence[1]["domain"] == "example.org"

    assert evidence[2]["domain"] == "www.sec.gov"

    print("Domain identification: PASSED")

    print("\nTEST 3: PUBLISHER METADATA")

    assert (
        evidence[0]["provider"]
        == "Example Financial Publisher"
    )

    assert evidence[1]["provider"] is None

    print("Publisher metadata: PASSED")

    print("\nTEST 4: SOURCE CLASSIFICATION")

    assert evidence[0]["source_type"] == "web_source"

    assert evidence[2]["source_type"] == "sec_document_link"

    print("Source classification: PASSED")

    print("\nTEST 5: PUBLICATION DATE")

    assert evidence[0]["published_at"] == "2026-12-01"

    assert evidence[1]["published_at"] is None

    print("Publication metadata: PASSED")

    print("\nTEST 6: EVIDENCE VERIFICATION STATUS")

    for item in evidence:

        assert item["verified"] is False

        assert item["content_analyzed"] is False

    print("Evidence status: PASSED")

    print("\nTEST 7: EVIDENCE SUMMARY")

    summary = extractor.summarize(evidence)

    print(summary)

    assert summary["total_links"] == 3

    assert summary["sec_links"] == 1

    assert summary["web_links"] == 2

    assert summary["identified_publishers"] == 1

    assert summary["verified_links"] == 0

    print("Evidence summary: PASSED")

    print("\n" + "=" * 60)
    print("ALL PROVIDER MAPPING TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    main()