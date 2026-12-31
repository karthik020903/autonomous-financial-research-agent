from app.tools.sec_filing_analyzer import SECFilingAnalyzer


def main():

    analyzer = SECFilingAnalyzer(
        user_agent="LocalDevelopmentTest test@example.com"
    )

    sample_html = """
    <html>
    <body>

    <h1>FORM 10-K</h1>

    <p>For the Fiscal Year Ended June 30, 2026</p>

    <h2>TABLE OF CONTENTS</h2>

    <p>Item 1A. Risk Factors</p>
    <p>Page 12</p>

    <p>Item 7. Management's Discussion and Analysis</p>
    <p>Page 30</p>

    <h2>ITEM 1A. RISK FACTORS</h2>

    <p>
    The company faces strong competition across
    cloud computing, software, and infrastructure.
    These conditions may affect revenue and profitability.
    The company also faces cybersecurity,
    regulatory, and operational risks.
    </p>

    <p>
    Investments in infrastructure may increase
    operating expenses and financial commitments.
    Changes in customer demand may affect growth.
    </p>

    <h2>ITEM 1B. UNRESOLVED STAFF COMMENTS</h2>

    <p>No unresolved comments.</p>

    <h2>ITEM 7. MANAGEMENT'S DISCUSSION AND ANALYSIS</h2>

    <p>
    Management discusses financial performance,
    infrastructure investment, operating expenses,
    cloud growth, and revenue development.
    </p>

    <p>
    The company evaluates trends in customer demand,
    costs, business performance, investments,
    and financial operating conditions.
    </p>

    <h2>ITEM 7A. MARKET RISK</h2>

    <p>Market risk discussion.</p>

    </body>
    </html>
    """

    print("=" * 60)
    print("SEC SECTION EXTRACTION TEST")
    print("=" * 60)

    result = analyzer.analyze_html(sample_html)

    print("\nTEST 1: REPORTING PERIOD")

    assert result["reporting_period"] == "June 30, 2026"

    print("Reporting period detection: PASSED")

    print("\nTEST 2: RISK FACTOR EXTRACTION")

    risk = result["risk_factors"]

    assert risk["found"] is True

    assert "strong competition" in risk["excerpt"]

    assert "No unresolved comments" not in risk["excerpt"]

    assert risk["boundary_detected"] is True

    print("Risk factor extraction: PASSED")

    print("\nTEST 3: MD&A EXTRACTION")

    mda = result["management_discussion"]

    assert mda["found"] is True

    assert "infrastructure investment" in mda["excerpt"]

    assert "Market risk discussion" not in mda["excerpt"]

    assert mda["boundary_detected"] is True

    print("MD&A extraction: PASSED")

    print("\nTEST 4: VERIFICATION STATUS")

    assert risk["verified_section"] is False

    assert mda["verified_section"] is False

    assert result["extraction_verified"] is False

    print("Verification status: PASSED")

    print("\nTEST 5: EXTRACTION SUMMARY")

    print("Risk Section Length:", risk["section_length"])
    print("MD&A Section Length:", mda["section_length"])
    print("Reporting Period:", result["reporting_period"])

    print("\n" + "=" * 60)
    print("ALL SEC SECTION EXTRACTION TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    main()