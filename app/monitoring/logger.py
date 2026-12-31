import json
import logging
import os
from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class JSONFormatter(logging.Formatter):

    def format(self, record):
        data = {
            "timestamp": datetime.fromtimestamp(
                record.created, timezone.utc
            ).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        if record.exc_info:
            data["exception"] = self.formatException(
                record.exc_info
            )

        return json.dumps(data, default=str)


def get_logger(
    name="financial_research_agent",
    log_dir=None,
    max_bytes=5_000_000,
    backup_count=3,
):
    logger = logging.getLogger(name)

    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)

    logger.setLevel(level)

    if logger.handlers:
        return logger

    directory = (
        Path(log_dir)
        if log_dir is not None
        else PROJECT_ROOT / "logs"
    )

    directory.mkdir(
        parents=True,
        exist_ok=True
    )

    file_handler = RotatingFileHandler(
        directory / "application.log",
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )

    file_handler.setFormatter(JSONFormatter())

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(
        logging.Formatter(
            "%(levelname)s | %(name)s | %(message)s"
        )
    )

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    logger.propagate = False

    return logger