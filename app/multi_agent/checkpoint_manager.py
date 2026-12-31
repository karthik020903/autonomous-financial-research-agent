import sqlite3
import uuid

from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver


class CheckpointManager:

    def __init__(
        self,
        db_path="data/langgraph_checkpoints.db"
    ):

        self.db_path = Path(db_path)

        self.connection = sqlite3.connect(
            str(self.db_path),
            check_same_thread=False
        )

        self.checkpointer = SqliteSaver(
            self.connection
        )

        self.checkpointer.setup()

    @staticmethod
    def new_thread_id():

        return str(uuid.uuid4())

    @staticmethod
    def config(thread_id):

        if not thread_id:
            raise ValueError(
                "thread_id is required"
            )

        return {
            "configurable": {
                "thread_id": str(thread_id)
            }
        }

    def get_checkpointer(self):

        return self.checkpointer

    def close(self):

        self.connection.close()