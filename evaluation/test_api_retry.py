import unittest

from unittest.mock import patch

from app.resilience.retry_handler import (
    retry_api_call,
    RetryableAPIError,
    PermanentAPIError,
    RateLimitError,
    APIRequestTimeout,
)


class APIRetryTests(unittest.TestCase):

    def test_success_first_attempt(self):

        calls = {"count": 0}

        @retry_api_call(
            max_attempts=3,
            base_delay=0,
            jitter=False
        )
        def operation():

            calls["count"] += 1
            return "success"

        result = operation()

        self.assertEqual(result, "success")
        self.assertEqual(calls["count"], 1)

    def test_retry_then_success(self):

        calls = {"count": 0}

        @retry_api_call(
            max_attempts=3,
            base_delay=0,
            jitter=False
        )
        def operation():

            calls["count"] += 1

            if calls["count"] < 3:
                raise RetryableAPIError(
                    "Temporary failure"
                )

            return "recovered"

        result = operation()

        self.assertEqual(result, "recovered")
        self.assertEqual(calls["count"], 3)

    def test_max_attempts(self):

        calls = {"count": 0}

        @retry_api_call(
            max_attempts=3,
            base_delay=0,
            jitter=False
        )
        def operation():

            calls["count"] += 1

            raise RetryableAPIError(
                "Service unavailable"
            )

        with self.assertRaises(
            RetryableAPIError
        ):
            operation()

        self.assertEqual(calls["count"], 3)

    def test_permanent_error_no_retry(self):

        calls = {"count": 0}

        @retry_api_call(
            max_attempts=3,
            base_delay=0,
            jitter=False
        )
        def operation():

            calls["count"] += 1

            raise PermanentAPIError(
                "Invalid API key"
            )

        with self.assertRaises(
            PermanentAPIError
        ):
            operation()

        self.assertEqual(calls["count"], 1)

    def test_rate_limit_retry(self):

        calls = {"count": 0}

        @retry_api_call(
            max_attempts=3,
            base_delay=0,
            jitter=False
        )
        def operation():

            calls["count"] += 1

            if calls["count"] == 1:
                raise RateLimitError(
                    "Rate limit exceeded"
                )

            return "success"

        self.assertEqual(
            operation(),
            "success"
        )

        self.assertEqual(calls["count"], 2)

    def test_timeout_retry(self):

        calls = {"count": 0}

        @retry_api_call(
            max_attempts=2,
            base_delay=0,
            jitter=False
        )
        def operation():

            calls["count"] += 1

            if calls["count"] == 1:
                raise APIRequestTimeout(
                    "Request timed out"
                )

            return "success"

        self.assertEqual(
            operation(),
            "success"
        )

        self.assertEqual(calls["count"], 2)

    @patch(
        "app.resilience.retry_handler.time.sleep"
    )
    def test_exponential_backoff(self, mock_sleep):

        @retry_api_call(
            max_attempts=4,
            base_delay=1,
            max_delay=10,
            jitter=False
        )
        def operation():
            raise RetryableAPIError(
                "Temporary failure"
            )

        with self.assertRaises(
            RetryableAPIError
        ):
            operation()

        delays = [
            call.args[0]
            for call in mock_sleep.call_args_list
        ]

        self.assertEqual(
            delays,
            [1, 2, 4]
        )

    def test_invalid_attempts(self):

        with self.assertRaises(ValueError):

            retry_api_call(
                max_attempts=0
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)