import json
import logging
import tempfile
import unittest
import uuid

from pathlib import Path

from app.monitoring.logger import get_logger


class LoggingTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.logger_name = (
            f"test_logger_{uuid.uuid4().hex}"
        )

        self.logger = get_logger(
            name=self.logger_name,
            log_dir=self.temp_dir.name,
            max_bytes=500,
            backup_count=2,
        )

    def tearDown(self):
        for handler in self.logger.handlers[:]:
            handler.close()
            self.logger.removeHandler(handler)

        self.temp_dir.cleanup()

    def test_log_file_created(self):
        path = (
            Path(self.temp_dir.name)
            / "application.log"
        )

        self.assertTrue(path.exists())

    def test_json_log_format(self):
        self.logger.info("Research started")

        for handler in self.logger.handlers:
            handler.flush()

        path = (
            Path(self.temp_dir.name)
            / "application.log"
        )

        content = path.read_text(
            encoding="utf-8"
        ).strip()

        record = json.loads(content)

        self.assertEqual(
            record["message"],
            "Research started"
        )

        self.assertEqual(
            record["level"],
            "INFO"
        )

    def test_error_logging(self):
        try:
            raise ValueError("Synthetic test error")
        except ValueError:
            self.logger.exception(
                "Research workflow failed"
            )

        for handler in self.logger.handlers:
            handler.flush()

        files = list(
            Path(self.temp_dir.name).glob(
                "application.log*"
            )
        )

        combined = "\n".join(
            path.read_text(encoding="utf-8")
            for path in files
        )

        self.assertIn(
            "Research workflow failed",
            combined
        )

        self.assertIn(
            "Synthetic test error",
            combined
        )

    def test_log_rotation(self):
        for index in range(100):
            self.logger.info(
                f"Log message {index}"
            )

        files = list(
            Path(self.temp_dir.name).glob(
                "application.log*"
            )
        )

        self.assertGreater(
            len(files),
            1
        )

    def test_logger_reuse(self):
        reused = get_logger(
            name=self.logger_name,
            log_dir=self.temp_dir.name
        )

        self.assertIs(
            reused,
            self.logger
        )

        self.assertEqual(
            len(reused.handlers),
            2
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)