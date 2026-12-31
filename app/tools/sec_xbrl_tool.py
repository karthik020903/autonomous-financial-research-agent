import os

from app.resilience.http_retry import request_with_retry


class SECXBRLTool:

    def __init__(self, cik="0000789019"):

        self.cik = str(cik).zfill(10)

        if not self.cik.isdigit():
            raise ValueError("Invalid company CIK")

        self.user_agent = os.getenv(
            "SEC_USER_AGENT", ""
        ).strip()

        if not self.user_agent:
            raise ValueError(
                "SEC_USER_AGENT environment variable required"
            )

        self.url = (
            "https://data.sec.gov/api/xbrl/"
            f"companyfacts/CIK{self.cik}.json"
        )

    def fetch_company_facts(self):

        response = request_with_retry(
            url=self.url,
            headers={
                "User-Agent": self.user_agent,
                "Accept": "application/json"
            },
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    def get_metric(
        self,
        facts,
        concept,
        period_end,
        period_start=None,
        form="10-K"
    ):

        gaap = facts.get(
            "facts", {}
        ).get(
            "us-gaap", {}
        )

        concept_data = gaap.get(concept, {})

        observations = concept_data.get(
            "units", {}
        ).get(
            "USD", []
        )

        candidates = []

        for item in observations:

            if item.get("form") != form:
                continue

            if item.get("end") != period_end:
                continue

            if item.get("start") != period_start:
                continue

            if item.get("val") is None:
                continue

            candidates.append(item)

        if not candidates:
            return None

        selected = max(
            candidates,
            key=lambda item: (
                item.get("filed", ""),
                item.get("accn", "")
            )
        )

        return {
            "metric": concept,
            "value": str(selected["val"]),
            "unit": "USD",
            "period_start": selected.get("start"),
            "period_end": selected["end"],
            "source": "SEC EDGAR XBRL",
            "source_url": self.url,
            "filing_accession": selected.get("accn"),
            "filing_date": selected.get("filed"),
            "form": selected.get("form")
        }

    def get_financial_metrics(
        self,
        period_end,
        period_start=None,
        form="10-K"
    ):

        facts = self.fetch_company_facts()

        concepts = [
            "Revenues",
            "RevenueFromContractWithCustomerExcludingAssessedTax",
            "NetIncomeLoss",
            "Assets",
            "Liabilities",
            "StockholdersEquity"
        ]

        duration_concepts = {
            "Revenues",
            "RevenueFromContractWithCustomerExcludingAssessedTax",
            "NetIncomeLoss"
        }

        results = []

        for concept in concepts:

            start = (
                period_start
                if concept in duration_concepts
                else None
            )

            if (
                concept in duration_concepts
                and not period_start
            ):
                continue

            result = self.get_metric(
                facts=facts,
                concept=concept,
                period_end=period_end,
                period_start=start,
                form=form
            )

            if result is not None:
                results.append(result)

        return {
            "provider": "SEC EDGAR XBRL",
            "company": facts.get("entityName"),
            "cik": self.cik,
            "source_url": self.url,
            "reporting_period": period_end,
            "metrics_found": len(results),
            "metrics": results
        }