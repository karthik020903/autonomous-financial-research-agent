import json

from app.agents.gemini_analyzer import GeminiAnalyzer


class ReportGenerator:

    def __init__(self):

        self.analyzer = GeminiAnalyzer()

    def generate(
        self,
        research_data,
        memory_context=None
    ):

        company = research_data.get("company_info", {})

        company_name = company.get(
            "company_name",
            "Unknown Company"
        )

        if memory_context is None:
            memory_context = []

        prompt = f"""
You are a professional financial research analyst.

Create a comprehensive financial research report.

COMPANY:
{company_name}

CURRENT RESEARCH DATA:

{json.dumps(research_data, indent=2, default=str)}


PREVIOUS RESEARCH MEMORY:

{json.dumps(memory_context, indent=2, default=str)}


IMPORTANT INSTRUCTIONS:

1. Use current research data as the primary source.

2. Previous memory is historical context only.

3. Do not treat older stock prices or financial metrics
   as current information.

4. Do not invent financial figures.

5. Distinguish facts from interpretations.

6. Do not treat news headlines as verified facts.

7. Do not claim to have analyzed SEC filing contents
   unless those documents were actually retrieved.

8. Identify missing financial information.

9. Include source references when available.

10. Do not generate personalized investment advice.

11. If previous research contradicts current information,
    identify the difference and explain that the data
    may refer to different reporting periods.

12. Never invent historical comparisons.

13. Use clear and professional financial terminology.


REPORT STRUCTURE:


# 1. Executive Summary

Summarize company performance, market position,
main opportunities, and risks.


# 2. Company Overview

Include company name, ticker, sector,
industry, country, and business description.


# 3. Financial Performance

Include available:

- Revenue
- Net Income
- EPS
- Net Profit Margin

Calculate net profit margin only when
revenue and net income are available.


# 4. Stock Market Analysis

Include:

- Current Stock Price
- Market Capitalization
- P/E Ratio
- Forward P/E
- Beta
- Trading Volume
- 52-Week High
- 52-Week Low


# 5. Recent Market News

Discuss available news headlines.

Clearly distinguish reporting from interpretation.


# 6. SEC Regulatory Filings

Include:

- SEC Company Name
- CIK
- Filing Type
- Filing Date
- Official Filing URLs

Explain the purpose of 10-K, 10-Q, and 8-K.

Do not claim that filing contents were examined
unless they were retrieved.


# 7. Historical Research Memory

If previous reports are available:

- Summarize relevant historical insights.
- Mention timestamps.
- Identify useful context.
- Distinguish previous research from current facts.

If memory is unavailable, state that no
previous research context was supplied.


# 8. Business Opportunities

Identify potential opportunities based on
available evidence.


# 9. Risk Assessment

Discuss:

- Market Risk
- Financial Risk
- Competitive Risk
- Regulatory Risk
- Operational Risk


# 10. Multi-Source Research Analysis

Compare available information from:

- Yahoo Finance
- Google News
- SEC EDGAR
- Previous Research Memory

Identify evidence gaps and potential conflicts.

Do not claim independent source verification
unless verification actually occurred.


# 11. Research Conclusion

Provide an objective summary of the findings.

Do not provide unsupported buy or sell advice.


# 12. Data Limitations

Identify:

- Missing historical data
- Unavailable financial statements
- Unverified news information
- Incomplete SEC document analysis
- Potential data inconsistencies


# 13. Sources and References

List relevant source names and available URLs.

Do not fabricate source links.


FINAL INSTRUCTIONS:

Generate a detailed professional financial
research report using Markdown formatting.

Prioritize factual accuracy, transparency,
and clear explanations.
"""

        return self.analyzer.generate_report(prompt)