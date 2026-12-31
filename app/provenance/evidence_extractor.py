from urllib.parse import urlparse


class EvidenceExtractor:

    URL_FIELDS = {
        "url",
        "link",
        "filing_url",
        "source_url",
        "article_url"
    }

    PROVIDER_FIELDS = (
        "provider",
        "source_name",
        "publisher"
    )

    DATE_FIELDS = (
        "published_at",
        "publication_date",
        "published",
        "pub_date"
    )

    def valid_url(self, value):

        if not isinstance(value, str):
            return False

        try:
            parsed = urlparse(value.strip())

            return (
                parsed.scheme in ("http", "https")
                and bool(parsed.hostname)
                and parsed.username is None
                and parsed.password is None
            )

        except ValueError:
            return False

    def identify_domain(self, url):

        if not self.valid_url(url):
            return None

        parsed = urlparse(url)

        return parsed.hostname.lower()

    def classify_source(self, url):

        domain = self.identify_domain(url)

        if domain is None:
            return "unknown"

        if domain in ("sec.gov", "www.sec.gov"):
            return "sec_document_link"

        return "web_source"

    def extract(self, data):

        evidence = []
        seen = set()

        def visit(item, path="root"):

            if isinstance(item, list):

                for index, value in enumerate(item):

                    visit(
                        value,
                        f"{path}[{index}]"
                    )

            elif isinstance(item, dict):

                provider = next(
                    (
                        item[key]
                        for key in self.PROVIDER_FIELDS
                        if isinstance(item.get(key), str)
                        and item[key].strip()
                    ),
                    None
                )

                published_at = next(
                    (
                        item[key]
                        for key in self.DATE_FIELDS
                        if isinstance(item.get(key), str)
                        and item[key].strip()
                    ),
                    None
                )

                for key, value in item.items():

                    if (
                        key.lower() in self.URL_FIELDS
                        and self.valid_url(value)
                    ):

                        url = value.strip()

                        if url in seen:
                            continue

                        seen.add(url)

                        domain = self.identify_domain(url)

                        source_type = self.classify_source(url)

                        evidence.append({
                            "url": url,
                            "domain": domain,
                            "provider": provider,
                            "published_at": published_at,
                            "source_type": source_type,
                            "field_path": f"{path}.{key}",
                            "verified": False,
                            "content_analyzed": False
                        })

                    elif isinstance(value, (dict, list)):

                        visit(
                            value,
                            f"{path}.{key}"
                        )

        visit(data)

        return evidence

    def summarize(self, evidence):

        if not isinstance(evidence, list):
            raise TypeError(
                "Evidence must be a list"
            )

        sec_links = 0
        web_links = 0
        identified_publishers = 0

        for item in evidence:

            source_type = item.get("source_type")

            if source_type == "sec_document_link":
                sec_links += 1

            elif source_type == "web_source":
                web_links += 1

            if item.get("provider"):
                identified_publishers += 1

        return {
            "total_links": len(evidence),
            "sec_links": sec_links,
            "web_links": web_links,
            "identified_publishers": identified_publishers,
            "verified_links": sum(
                1 for item in evidence
                if item.get("verified") is True
            )
        }