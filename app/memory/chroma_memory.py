import chromadb

from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4


class ChromaMemory:

    def __init__(self):

        self.project_root = Path(__file__).resolve().parents[2]

        self.database_path = (
            self.project_root / "chroma_db"
        )

        self.database_path.mkdir(
            parents=True,
            exist_ok=True
        )

        self.client = chromadb.PersistentClient(
            path=str(self.database_path)
        )

        self.collection = (
            self.client.get_or_create_collection(
                name="financial_research_memory"
            )
        )

    def save_report(self, ticker, report):

        ticker = ticker.strip().upper()

        if not ticker:
            raise ValueError("Ticker cannot be empty")

        if not isinstance(report, str) or not report.strip():
            raise ValueError("Report cannot be empty")

        report_id = str(uuid4())

        timestamp = datetime.now(
            timezone.utc
        ).isoformat()

        self.collection.add(

            ids=[report_id],

            documents=[report],

            metadatas=[{
                "ticker": ticker,
                "timestamp": timestamp,
                "type": "financial_research_report"
            }]
        )

        return {
            "status": "success",
            "report_id": report_id,
            "ticker": ticker,
            "timestamp": timestamp
        }

    def search_reports(self, query, limit=3, ticker=None):

        if not isinstance(query, str) or not query.strip():
            return []

        if self.collection.count() == 0:
            return []

        limit = max(1, int(limit))

        query_args = {
            "query_texts": [query],
            "n_results": min(
                limit,
                self.collection.count()
            ),
            "include": [
                "documents",
                "metadatas",
                "distances"
            ]
        }

        if ticker:
            query_args["where"] = {
                "ticker": ticker.strip().upper()
            }

        results = self.collection.query(**query_args)

        matching_reports = []

        ids = results["ids"][0]
        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        for index, report_id in enumerate(ids):

            matching_reports.append({
                "report_id": report_id,
                "report": documents[index],
                "metadata": metadatas[index],
                "distance": distances[index]
            })

        return matching_reports

    def get_total_reports(self):

        return self.collection.count()