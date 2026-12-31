import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from app.memory.chroma_memory import ChromaMemory


class MemoryManager:

    def __init__(self):

        self.project_root = Path(__file__).resolve().parents[2]

        self.data_directory = self.project_root / "data"

        self.data_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        self.episodic_file = (
            self.data_directory / "episodic_memory.json"
        )

        # Layer 1: Short-term memory
        self.short_term_memory = []

        # Layer 3: Semantic memory
        self.semantic_memory = ChromaMemory()

        # Initialize Layer 2: Episodic memory
        if not self.episodic_file.exists():

            self.episodic_file.write_text(
                "[]",
                encoding="utf-8"
            )

    def get_timestamp(self):

        return datetime.now(
            timezone.utc
        ).isoformat()

    # -----------------------------------
    # LAYER 1: SHORT-TERM MEMORY
    # -----------------------------------

    def add_short_term_memory(self, role, content):

        record = {
            "role": role,
            "content": content,
            "timestamp": self.get_timestamp()
        }

        self.short_term_memory.append(record)

        return record

    def get_short_term_memory(self):

        return list(self.short_term_memory)

    def clear_short_term_memory(self):

        self.short_term_memory.clear()

    # -----------------------------------
    # LAYER 2: EPISODIC MEMORY
    # -----------------------------------

    def load_episodic_memory(self):

        with open(
            self.episodic_file,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    def save_episode(
        self,
        ticker,
        summary,
        report_id=None,
        status="completed"
    ):

        episodes = self.load_episodic_memory()

        episode = {
            "episode_id": str(uuid4()),
            "ticker": ticker.strip().upper(),
            "summary": summary,
            "report_id": report_id,
            "status": status,
            "timestamp": self.get_timestamp()
        }

        episodes.append(episode)

        with open(
            self.episodic_file,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                episodes,
                file,
                indent=4
            )

        return episode

    def get_episodes(self, ticker=None):

        episodes = self.load_episodic_memory()

        if ticker:

            ticker = ticker.strip().upper()

            episodes = [
                episode
                for episode in episodes
                if episode["ticker"] == ticker
            ]

        return episodes

    # -----------------------------------
    # LAYER 3: SEMANTIC MEMORY
    # -----------------------------------

    def save_semantic_memory(self, ticker, report):

        return self.semantic_memory.save_report(
            ticker=ticker,
            report=report
        )

    def search_semantic_memory(
        self,
        query,
        ticker=None,
        limit=3
    ):

        return self.semantic_memory.search_reports(
            query=query,
            ticker=ticker,
            limit=limit
        )

    # -----------------------------------
    # COMPLETE MEMORY WORKFLOW
    # -----------------------------------

    def save_research_session(
        self,
        ticker,
        report,
        summary
    ):

        ticker = ticker.strip().upper()

        # Save full report in vector memory
        semantic_result = self.save_semantic_memory(
            ticker,
            report
        )

        # Save research session metadata
        episode = self.save_episode(
            ticker=ticker,
            summary=summary,
            report_id=semantic_result["report_id"]
        )

        # Record completion in current session
        self.add_short_term_memory(
            role="system",
            content=f"Completed research for {ticker}"
        )

        return {
            "semantic_memory": semantic_result,
            "episodic_memory": episode,
            "status": "success"
        }