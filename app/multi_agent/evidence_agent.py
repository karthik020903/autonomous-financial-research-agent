from urllib.parse import urlparse


class EvidenceVerificationAgent:

    @staticmethod
    def valid_url(value):

        if not isinstance(value, str):
            return False

        parsed = urlparse(value)

        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.netloc)
        )

    def extract_urls(self, data):

        urls = set()

        def visit(value):

            if isinstance(value, dict):

                for key, item in value.items():

                    if key in (
                        "url",
                        "link",
                        "source_url",
                        "filing_url"
                    ):

                        if self.valid_url(item):
                            urls.add(item)

                    if isinstance(item, (dict, list)):
                        visit(item)

            elif isinstance(value, list):

                for item in value:
                    visit(item)

        visit(data)

        return sorted(urls)

    def inspect(self, agent_results):

        sources = []
        warnings = []

        successful_agents = 0

        for agent_name, execution in agent_results.items():

            if not isinstance(execution, dict):

                warnings.append(
                    f"{agent_name}: invalid tool response"
                )

                continue

            if execution.get("status") != "success":

                warnings.append(
                    f"{agent_name}: tool execution unsuccessful"
                )

                continue

            successful_agents += 1

            data = execution.get("result")

            if data is None:

                warnings.append(
                    f"{agent_name}: missing tool result"
                )

                continue

            urls = self.extract_urls(data)

            for url in urls:

                sources.append({
                    "agent": agent_name,
                    "url": url
                })

            if not urls:

                warnings.append(
                    f"{agent_name}: no source URLs found"
                )

            if agent_name == "financial":

                if isinstance(data, dict):

                    if data.get("conflict_count", 0) > 0:

                        warnings.append(
                            "Financial discrepancies detected"
                        )

                    if not data.get(
                        "cross_source_verified", False
                    ):

                        warnings.append(
                            "Financial cross-source comparison incomplete"
                        )

            if agent_name == "sec":

                if isinstance(data, dict):

                    if not data.get(
                        "extraction_verified", False
                    ):

                        warnings.append(
                            "SEC section extraction is not independently verified"
                        )

        unique_sources = {
            record["url"]
            for record in sources
        }

        if successful_agents == 0:

            status = "failed"

        elif warnings:

            status = "partial"

        else:

            status = "complete"

        return {
            "status": status,
            "successful_agents": successful_agents,
            "sources_found": len(unique_sources),
            "sources": sources,
            "warnings": warnings
        }