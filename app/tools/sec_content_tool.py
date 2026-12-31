import os

from app.tools.sec_edgar_tool import SECEdgarTool
from app.tools.sec_filing_analyzer import SECFilingAnalyzer
from app.provenance.evidence_extractor import EvidenceExtractor


class SECContentTool:

    def __init__(
        self,
        ticker,
        sec_tool=None,
        analyzer=None
    ):

        self.ticker = ticker.strip().upper()

        if not self.ticker:
            raise ValueError("Stock ticker cannot be empty")

        self.sec_tool = sec_tool or SECEdgarTool()

        self.extractor = EvidenceExtractor()

        self.analyzer = analyzer

    def get_analyzer(self):

        if self.analyzer is not None:
            return self.analyzer

        user_agent = os.getenv(
            "SEC_USER_AGENT", ""
        ).strip()

        if not user_agent:
            raise ValueError(
                "SEC_USER_AGENT is not configured"
            )

        self.analyzer = SECFilingAnalyzer(
            user_agent=user_agent
        )

        return self.analyzer

    def find_filing_candidates(self, data):

        candidates = []
        seen = set()

        url_fields = {
            "url",
            "link",
            "filing_url",
            "source_url"
        }

        def visit(item, parent_form=None):

            if isinstance(item, list):

                for value in item:
                    visit(value, parent_form)

            elif isinstance(item, dict):

                form = (
                    item.get("form")
                    or item.get("form_type")
                    or item.get("filing_type")
                    or parent_form
                )

                filing_date = (
                    item.get("filing_date")
                    or item.get("filed_at")
                )

                for key, value in item.items():

                    if (
                        key.lower() in url_fields
                        and isinstance(value, str)
                        and self.extractor.valid_url(value)
                        and self.extractor.classify_source(value)
                        == "sec_document_link"
                    ):

                        url = value.strip()

                        if url not in seen:

                            seen.add(url)

                            candidates.append({
                                "url": url,
                                "form": form,
                                "filing_date": filing_date
                            })

                    elif isinstance(value, (list, dict)):
                        visit(value, form)

        visit(data)

        return candidates

    def select_filing(self, filings):

        candidates = self.find_filing_candidates(
            filings
        )

        if not candidates:
            raise ValueError(
                "No SEC filing document URLs found"
            )

        for preferred_form in ("10-K", "10-Q"):

            for candidate in candidates:

                form = str(
                    candidate.get("form") or ""
                ).upper().strip()

                if form == preferred_form:
                    return candidate

        return candidates[0]

    def analyze(self):

        analyzer = self.get_analyzer()

        filings = self.sec_tool.get_company_filings(
            self.ticker,
            limit=10
        )

        selected = self.select_filing(filings)

        url = selected["url"]

        result = analyzer.analyze_filing(url)

        risk = result["risk_factors"]
        mda = result["management_discussion"]

        return {
            "ticker": self.ticker,
            "tool": "sec_filing_content",
            "status": "content_retrieved",

            "provider": "SEC EDGAR",
            "source_url": url,

            "filing_type": selected.get("form"),
            "filing_date": selected.get("filing_date"),

            "reporting_period": result.get(
                "reporting_period"
            ),

            "retrieved_at": result["retrieved_at"],
            "text_length": result["text_length"],

            "risk_factors": {
                "found": risk["found"],
                "excerpt": (
                    risk.get("excerpt") or ""
                )[:6000],
                "section_length": risk.get(
                    "section_length"
                ),
                "boundary_detected": risk.get(
                    "boundary_detected", False
                ),
                "truncated": risk.get(
                    "truncated", False
                ),
                "verified_section": False
            },

            "management_discussion": {
                "found": mda["found"],
                "excerpt": (
                    mda.get("excerpt") or ""
                )[:6000],
                "section_length": mda.get(
                    "section_length"
                ),
                "boundary_detected": mda.get(
                    "boundary_detected", False
                ),
                "truncated": mda.get(
                    "truncated", False
                ),
                "verified_section": False
            },

            "content_analyzed": result[
                "content_analyzed"
            ],

            "extraction_verified": False,

            "limitations": [
                "Section boundaries are automatically detected.",
                "Complete section extraction is not independently verified.",
                "Excerpts may be truncated.",
                "Financial claims require separate verification."
            ]
        }