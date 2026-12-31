import os
import re
import requests

from pathlib import Path
from dotenv import load_dotenv

from app.resilience.http_retry import request_with_retry


PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")


class SECEdgarTool:

    def __init__(self):

        user_agent = os.getenv("SEC_USER_AGENT")

        if not user_agent:
            raise ValueError(
                "SEC_USER_AGENT is missing from .env"
            )

        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent": user_agent,
            "Accept-Encoding": "gzip, deflate",
            "Accept": "application/json"
        })

        self.base_url = "https://data.sec.gov"

    def get_json(self, url):

        response = request_with_retry(
            url=url,
            session=self.session,
            timeout=20
        )

        response.raise_for_status()

        return response.json()

    def get_company_cik(self, ticker):

        ticker = ticker.strip().upper()

        if not re.fullmatch(r"[A-Z0-9.\-]+", ticker):
            raise ValueError("Invalid ticker format")

        url = (
            "https://www.sec.gov/files/"
            "company_tickers.json"
        )

        companies = self.get_json(url)

        for company in companies.values():

            if company["ticker"].upper() == ticker:

                return {
                    "ticker": ticker,
                    "company_name": company["title"],
                    "cik": str(
                        company["cik_str"]
                    ).zfill(10)
                }

        raise ValueError(
            f"Company not found in SEC database: {ticker}"
        )

    def get_company_filings(self, ticker, limit=10):

        company = self.get_company_cik(ticker)

        cik = company["cik"]

        url = (
            f"{self.base_url}/submissions/"
            f"CIK{cik}.json"
        )

        data = self.get_json(url)

        recent = data.get(
            "filings", {}
        ).get("recent", {})

        forms = recent.get("form", [])

        filing_dates = recent.get(
            "filingDate", []
        )

        accession_numbers = recent.get(
            "accessionNumber", []
        )

        primary_documents = recent.get(
            "primaryDocument", []
        )

        filings = []

        count = min(
            len(forms),
            len(filing_dates),
            len(accession_numbers),
            len(primary_documents)
        )

        for i in range(count):

            form = forms[i]

            if form not in [
                "10-K",
                "10-Q",
                "8-K"
            ]:
                continue

            accession = accession_numbers[i]

            accession_clean = accession.replace(
                "-", ""
            )

            document = primary_documents[i]

            filing_url = (
                "https://www.sec.gov/Archives/edgar/data/"
                f"{int(cik)}/"
                f"{accession_clean}/"
                f"{document}"
            )

            filings.append({
                "form": form,
                "filing_date": filing_dates[i],
                "accession_number": accession,
                "filing_url": filing_url
            })

            if len(filings) >= limit:
                break

        return {
            "ticker": ticker.upper(),
            "company_name": company["company_name"],
            "cik": cik,
            "filings": filings
        }