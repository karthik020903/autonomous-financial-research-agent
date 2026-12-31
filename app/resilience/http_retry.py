import requests

from app.resilience.retry_handler import (
    retry_api_call,
    RetryableAPIError,
    RateLimitError,
    PermanentAPIError,
    APIRequestTimeout,
)


RETRYABLE_STATUS_CODES = {
    408, 429, 500, 502, 503, 504
}


def request_with_retry(
    url,
    session=None,
    headers=None,
    timeout=30,
):

    client = session if session is not None else requests

    @retry_api_call(
        max_attempts=3,
        base_delay=1,
        max_delay=8,
        jitter=True
    )
    def execute():

        try:

            response = client.get(
                url,
                headers=headers,
                timeout=timeout
            )

        except requests.Timeout as error:

            raise APIRequestTimeout(
                "HTTP request timed out"
            ) from error

        except requests.ConnectionError as error:

            raise RetryableAPIError(
                "HTTP connection failed"
            ) from error

        status = response.status_code

        if status == 429:

            raise RateLimitError(
                "HTTP rate limit exceeded"
            )

        if status in RETRYABLE_STATUS_CODES:

            raise RetryableAPIError(
                f"Temporary HTTP error: {status}"
            )

        if status >= 400:

            raise PermanentAPIError(
                f"Permanent HTTP error: {status}"
            )

        return response

    return execute()