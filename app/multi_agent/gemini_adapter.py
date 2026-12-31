import os

from app.resilience.retry_handler import (
    retry_api_call,
    RetryableAPIError,
    RateLimitError,
)


class GeminiAdapter:

    def __init__(self):

        self.api_key = os.getenv(
            "GEMINI_API_KEY", ""
        ).strip()

        if not self.api_key:

            raise ValueError(
                "GEMINI_API_KEY is not configured"
            )

        try:

            from google import genai

        except ImportError:

            raise ImportError(
                "google-genai package is required"
            )

        self.client = genai.Client(
            api_key=self.api_key
        )

        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

    @retry_api_call(
        max_attempts=3,
        base_delay=1,
        max_delay=8,
        jitter=True
    )
    def generate_content(self, prompt):

        try:

            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )

            return response

        except Exception as error:

            status = getattr(
                error,
                "code",
                None
            )

            if status == 429:

                raise RateLimitError(
                    "Gemini rate limit exceeded"
                ) from error

            if status in {
                408, 500, 502, 503, 504
            }:

                raise RetryableAPIError(
                    "Temporary Gemini API failure"
                ) from error

            raise