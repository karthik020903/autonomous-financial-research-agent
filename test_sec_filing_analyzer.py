from app.tools.sec_filing_analyzer import SECFilingAnalyzer


def main():

    print("=" * 60)
    print("SEC FILING ANALYZER TEST")
    print("=" * 60)

    analyzer = SECFilingAnalyzer(
        user_agent="LocalDevelopmentTest test@example.com"
    )

    sample_html = """
    <html>
        <head>
            <title>Sample Filing</title>
        </head>

        <body>

            <h1>Annual Report</h1>

            <h2>Item 1A. Risk Factors</h2>

            <p>
                The company faces competition,
                cybersecurity threats, and
                operational uncertainty.
            </p>

            <h2>
                Item 7. Management's Discussion and Analysis
            </h2>

            <p>
                Management discusses revenue,
                operating performance,
                and business conditions.
            </p>

        </body>
    </html>
    """

    print("\nTEST 1: HTML TEXT EXTRACTION")

    text = analyzer.html_to_text(sample_html)

    assert "Annual Report" in text
    assert "Risk Factors" in text

    print("HTML extraction: PASSED")

    print("\nTEST 2: RISK FACTOR DETECTION")

    result = analyzer.analyze_html(sample_html)

    assert result["risk_factors"]["found"] is True

    print("Risk factor detection: PASSED")

    print("\nTEST 3: MANAGEMENT DISCUSSION DETECTION")

    assert result["management_discussion"]["found"] is True

    print("MD&A detection: PASSED")

    print("\nTEST 4: EXTRACTION STATUS")

    assert result["status"] == "processed"
    assert result["content_analyzed"] is True
    assert result["extraction_verified"] is False

    print("Extraction status: PASSED")

    print("\nTEST 5: INVALID URL HANDLING")

    try:

        analyzer.validate_url(
            "https://example.com/filing.html"
        )

    except ValueError:

        print("Invalid URL handling: PASSED")

    else:

        raise AssertionError(
            "Invalid SEC URL was accepted"
        )

    print("\nTEST 6: EMPTY DOCUMENT HANDLING")

    empty_result = analyzer.analyze_html(
        "<html><body></body></html>"
    )

    assert empty_result["risk_factors"]["found"] is False

    assert (
        empty_result["management_discussion"]["found"]
        is False
    )

    print("Empty document handling: PASSED")

    print("\n" + "=" * 60)
    print("ALL SEC FILING ANALYZER TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    main()