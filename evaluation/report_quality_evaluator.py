import re
from decimal import Decimal, InvalidOperation
from urllib.parse import urlparse


class ReportQualityEvaluator:

    REQUIRED_SECTIONS = {
        "executive_summary": (
            "executive summary",
            "overview",
        ),
        "financial_analysis": (
            "financial analysis",
            "financial performance",
        ),
        "risk_analysis": (
            "risk analysis",
            "risk factors",
        ),
        "sources": (
            "sources",
            "references",
        ),
    }

    MONEY_PATTERN = re.compile(
        r"(?<![\w])"
        r"(?P<currency>USD\s*|\$)"
        r"(?P<amount>\d[\d,]*(?:\.\d+)?)"
        r"(?:\s*(?P<scale>billion|million|thousand))?",
        re.IGNORECASE,
    )

    URL_PATTERN = re.compile(r"https?://[^\s<>)\]]+")

    def _valid_url(self, url):
        parsed = urlparse(url)
        return (
            parsed.scheme in {"http", "https"}
            and bool(parsed.netloc)
        )

    def evaluate(self, report, evidence=None):
        evidence = evidence or {}

        if not isinstance(report, str):
            report = ""

        text = report.strip()
        lowered = text.lower()

        sections = {
            name: any(
                phrase in lowered
                for phrase in alternatives
            )
            for name, alternatives in self.REQUIRED_SECTIONS.items()
        }

        missing_sections = [
            name
            for name, present in sections.items()
            if not present
        ]

        urls = [
            url.rstrip(".,;")
            for url in self.URL_PATTERN.findall(text)
        ]

        valid_urls = [
            url for url in urls
            if self._valid_url(url)
        ]

        money_values = []

        for match in self.MONEY_PATTERN.finditer(text):
            amount_text = match.group("amount").replace(",", "")

            try:
                amount = Decimal(amount_text)
            except InvalidOperation:
                continue

            scale = (match.group("scale") or "").lower()

            multiplier = {
                "": Decimal("1"),
                "thousand": Decimal("1000"),
                "million": Decimal("1000000"),
                "billion": Decimal("1000000000"),
            }[scale]

            money_values.append({
                "raw": match.group(0),
                "value": amount * multiplier,
            })

        warnings = []

        if not text:
            warnings.append("Report is empty")

        if missing_sections:
            warnings.append(
                "Missing sections: "
                + ", ".join(missing_sections)
            )

        if not valid_urls:
            warnings.append("No valid source URLs found")

        if not money_values:
            warnings.append(
                "No recognizable USD financial figures found"
            )

        # Compare only explicitly supplied expected values.
        unsupported_figures = []

        expected_values = evidence.get("expected_values", [])

        normalized_expected = set()

        for value in expected_values:
            try:
                normalized_expected.add(
                    Decimal(str(value))
                )
            except InvalidOperation:
                continue

        if normalized_expected:
            for item in money_values:
                if item["value"] not in normalized_expected:
                    unsupported_figures.append(item["raw"])

        if unsupported_figures:
            warnings.append(
                "Financial figures not found in supplied evidence: "
                + ", ".join(unsupported_figures)
            )

        # Detect direct textual contradictions.
        contradictions = []

        contradiction_pairs = [
            ("revenue increased", "revenue decreased"),
            ("profit increased", "profit decreased"),
            ("net income increased", "net income decreased"),
        ]

        for positive, negative in contradiction_pairs:
            if positive in lowered and negative in lowered:
                contradictions.append(
                    f"{positive} / {negative}"
                )

        if contradictions:
            warnings.append(
                "Potential contradictions: "
                + ", ".join(contradictions)
            )

        score_components = {
            "sections": (
                sum(sections.values())
                / len(sections)
            ),
            "sources": 1.0 if valid_urls else 0.0,
            "financial_figures": (
                1.0 if money_values else 0.0
            ),
            "evidence_alignment": (
                1.0
                if normalized_expected and not unsupported_figures
                else 0.0
            ),
            "consistency": (
                1.0 if not contradictions else 0.0
            ),
        }

        score = round(
            sum(score_components.values())
            / len(score_components) * 100,
            2
        )

        return {
            "score": score,
            "sections": sections,
            "missing_sections": missing_sections,
            "source_urls": valid_urls,
            "financial_figures": money_values,
            "unsupported_figures": unsupported_figures,
            "contradictions": contradictions,
            "warnings": warnings,
            "score_components": score_components,
        }