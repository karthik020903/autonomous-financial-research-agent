import json


class ReportSynthesisAgent:

    def __init__(self, gemini_client=None):

        self.gemini_client = gemini_client

    def build_prompt(self, state):

        evidence = state.get(
            "evidence_result", {}
        )

        financial = state.get(
            "financial_result", {}
        )

        sec = state.get(
            "sec_result", {}
        )

        news = state.get(
            "news_result", {}
        )

        payload = {
            "ticker": state.get("ticker"),
            "research_question": state.get("query"),
            "financial": financial,
            "sec": sec,
            "news": news,
            "evidence": evidence
        }

        return f"""
You are a financial research synthesis agent.

Create a structured, evidence-grounded report.

RULES:

1. Use only the provided tool observations.
2. Do not invent financial values or market events.
3. Clearly distinguish verified numerical comparisons
   from independently verified original disclosures.
4. If financial comparisons contain conflicts,
   report the discrepancies.
5. Do not claim SEC sections are complete when
   extraction_verified is false.
6. Include source URLs when available.
7. Clearly identify failed or unavailable tools.
8. Do not fabricate publication dates.
9. Include evidence limitations.
10. Do not provide personalized investment advice.

REPORT STRUCTURE:

1. Executive Summary
2. Financial Analysis
3. SEC Risk Analysis
4. Market News Analysis
5. Evidence Verification
6. Limitations and Conclusion

RESEARCH OBSERVATIONS:

{json.dumps(payload, indent=2, default=str)}
"""

    def generate(self, state):

        prompt = self.build_prompt(state)

        if self.gemini_client is None:

            return self.fallback_report(state)

        try:

            response = self.gemini_client.generate_content(
                prompt
            )

            text = getattr(
                response,
                "text",
                None
            )

            if text:
                return text

        except Exception as error:

            print(
                "Gemini synthesis error:",
                str(error)
            )

        return self.fallback_report(state)

    def fallback_report(self, state):

        financial = state.get(
            "financial_result", {}
        ).get("result", {})

        evidence = state.get(
            "evidence_result", {}
        )

        return f"""
# Financial Research Report

Ticker: {state.get("ticker")}

Research Question:
{state.get("query")}

## Financial Verification

Status: {financial.get("status", "unavailable")}

SEC Records: {financial.get("sec_record_count", 0)}
External Records: {financial.get("external_record_count", 0)}
Matched: {financial.get("matched_count", 0)}
Conflicts: {financial.get("conflict_count", 0)}

## Evidence Verification

Status: {evidence.get("status", "unavailable")}

Sources Found: {evidence.get("sources_found", 0)}

Warnings:
{json.dumps(evidence.get("warnings", []), indent=2)}

## Limitations

This report summarizes available tool observations.
Missing evidence is not treated as verification.
"""