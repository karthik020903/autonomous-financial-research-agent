import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from app.resilience.retry_handler import (retry_api_call,RetryableAPIError,RateLimitError,APIRequestTimeout,
)


class FilingHTMLParser(HTMLParser):

    BLOCK_TAGS = {
        "p", "div", "br", "tr", "li",
        "h1", "h2", "h3", "h4", "h5", "h6"
    }

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):

        if tag in ("script", "style"):
            self.skip_depth += 1
            return

        if self.skip_depth:
            return

        if tag in self.BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):

        if tag in ("script", "style"):
            self.skip_depth = max(0, self.skip_depth - 1)
            return

        if not self.skip_depth and tag in self.BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):

        if not self.skip_depth:
            self.parts.append(data)

    def get_text(self):

        text = "".join(self.parts)

        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n\s*\n+", "\n", text)

        return text.strip()


class SECFilingAnalyzer:

    def __init__(self, user_agent):

        if not user_agent or not user_agent.strip():
            raise ValueError(
                "A declared SEC User-Agent is required"
            )

        self.user_agent = user_agent.strip()

    def validate_url(self, url):

        if not isinstance(url, str):
            raise ValueError("SEC URL must be a string")

        parsed = urlparse(url)

        if parsed.scheme != "https":
            raise ValueError("SEC URL must use HTTPS")

        if parsed.hostname != "www.sec.gov":
            raise ValueError("Only www.sec.gov is allowed")

        if parsed.username or parsed.password or parsed.port:
            raise ValueError("Invalid SEC URL authority")

        if not parsed.path.startswith("/Archives/edgar/data/"):
            raise ValueError("URL is not an EDGAR filing document")

        if not parsed.path.lower().endswith((".htm", ".html")):
            raise ValueError("Expected an HTML filing document")

        return True

    def fetch_filing(self, url):

        self.validate_url(url)

        @retry_api_call(
            max_attempts=3,
            base_delay=1,
            max_delay=8,
            jitter=True
        )
        def execute():

            request = Request(
                url,
                headers={
                    "User-Agent": self.user_agent,
                    "Accept-Encoding": "identity",
                    "Accept": "text/html"
                }
            )

            try:

                with urlopen(
                    request,
                    timeout=30
                ) as response:

                    final_url = response.geturl()

                    self.validate_url(final_url)

                    content_type = response.headers.get(
                        "Content-Type", ""
                    ).lower()

                    if "text/html" not in content_type:

                        raise ValueError(
                            f"Unexpected content type: {content_type}"
                        )

                    max_bytes = 15 * 1024 * 1024

                    content = response.read(
                        max_bytes + 1
                    )

                    if len(content) > max_bytes:

                        raise ValueError(
                            "Filing exceeds the configured size limit"
                        )

                    charset = (
                        response.headers.get_content_charset()
                        or "utf-8"
                    )

                    return content.decode(
                        charset,
                        errors="replace"
                    )

            except HTTPError as error:

                if error.code == 429:

                    raise RateLimitError(
                        "SEC rate limit exceeded"
                    ) from error

                if error.code in {
                    408, 500, 502, 503, 504
                }:

                    raise RetryableAPIError(
                        f"Temporary SEC HTTP error: {error.code}"
                    ) from error

                raise RuntimeError(
                    f"SEC HTTP error: {error.code}"
                ) from error

            except URLError as error:

                raise RetryableAPIError(
                    "SEC connection failed"
                ) from error

            except TimeoutError as error:

                raise APIRequestTimeout(
                    "SEC request timed out"
                ) from error

        return execute()
    
    def html_to_text(self, html):

        parser = FilingHTMLParser()

        parser.feed(html)
        parser.close()

        return parser.get_text()

    def find_section(
        self,
        text,
        heading_pattern,
        max_chars=12000
    ):

        matches = list(
            re.finditer(
                heading_pattern,
                text,
                flags=re.IGNORECASE
            )
        )

        if not matches:
            return {
                "found": False,
                "excerpt": None,
                "candidate_count": 0,
                "section_length": 0,
                "boundary_detected": False,
                "truncated": False,
                "verified_section": False
            }

        next_heading_pattern = (
            r"(?im)^[ \t]*"
            r"(?:ITEM[ \t]+\d{1,2}[A-Z]?"
            r"[ \t]*[.:\-]?[ \t]*[^\n]{0,110}"
            r"|PART[ \t]+[IVX]+[^\n]*)$"
        )

        candidates = []

        for match in matches:

            start = match.start()

            following_text = text[match.end():]

            next_heading = re.search(
                next_heading_pattern,
                following_text
            )

            if next_heading:

                end = (
                    match.end()
                    + next_heading.start()
                )

                boundary_detected = True

            else:

                end = len(text)
                boundary_detected = False

            section_text = text[start:end].strip()

            # Short passages are often table-of-contents entries.
            if len(section_text) < 150:
                continue

            candidates.append({
                "text": section_text,
                "length": len(section_text),
                "boundary_detected": boundary_detected
            })

        if not candidates:
            return {
                "found": False,
                "excerpt": None,
                "candidate_count": len(matches),
                "section_length": 0,
                "boundary_detected": False,
                "truncated": False,
                "verified_section": False
            }

        # Prefer substantial passages with a detected ending.
        bounded = [
            item for item in candidates
            if item["boundary_detected"]
        ]

        pool = bounded if bounded else candidates

        selected = max(
            pool,
            key=lambda item: item["length"]
        )

        section_text = selected["text"]

        return {
            "found": True,
            "excerpt": section_text[:max_chars],
            "candidate_count": len(matches),
            "section_length": len(section_text),
            "boundary_detected": selected[
                "boundary_detected"
            ],
            "truncated": len(section_text) > max_chars,
            "verified_section": False
        }
    def analyze_html(self, html, source_url=None):

        text = self.html_to_text(html)

        risk_factors = self.find_section(
            text,
            r"\bItem\s*1A\s*[.\-:]?\s*Risk\s+Factors\b"
        )

        mda = self.find_section(
            text,
            (
                r"\bItem\s*(?:7|2)\s*[.\-:]?\s*"
                r"Management[’']?s\s+Discussion\s+and\s+Analysis\b"
            )
        )

        period_match = re.search(
            (
                r"For\s+the\s+Fiscal\s+Year\s+Ended"
                r"\s+([A-Za-z]+\s+\d{1,2},\s+\d{4})"
            ),
            text,
            flags=re.IGNORECASE
        )

        reporting_period = (
            period_match.group(1)
            if period_match
            else None
        )

        return {
            "source_url": source_url,
            "retrieved_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "reporting_period": reporting_period,
            "text_length": len(text),
            "text_preview": text[:1000],
            "risk_factors": risk_factors,
            "management_discussion": mda,
            "content_analyzed": True,
            "extraction_verified": False,
            "status": "processed"
        }

    def analyze_filing(self, url):

        html = self.fetch_filing(url)

        return self.analyze_html(
            html,
            source_url=url
        )