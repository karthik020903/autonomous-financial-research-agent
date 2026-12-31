import random
import time

from functools import wraps

from app.monitoring.logger import get_logger


logger = get_logger()


class RetryableAPIError(Exception):
    """Temporary API failure that may succeed on retry."""


class PermanentAPIError(Exception):
    """Permanent API failure that should not be retried."""


class RateLimitError(RetryableAPIError):
    """API rate limit exceeded."""


class APIRequestTimeout(RetryableAPIError):
    """API request timed out."""


def retry_api_call(
    max_attempts=3,
    base_delay=1.0,
    max_delay=10.0,
    jitter=True,
):

    if max_attempts < 1:
        raise ValueError(
            "max_attempts must be at least 1"
        )

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            for attempt in range(
                1,
                max_attempts + 1
            ):

                try:

                    return function(
                        *args,
                        **kwargs
                    )

                except PermanentAPIError:

                    logger.error(
                        "Permanent API failure in %s",
                        function.__name__
                    )

                    raise

                except (
                    RetryableAPIError,
                    ConnectionError,
                    TimeoutError
                ) as error:

                    if attempt == max_attempts:

                        logger.error(
                            "API call failed after %s attempts: %s",
                            max_attempts,
                            function.__name__
                        )

                        raise

                    delay = min(
                        base_delay * (2 ** (attempt - 1)),
                        max_delay
                    )

                    if jitter:
                        delay *= random.uniform(
                            0.5,
                            1.5
                        )

                    logger.warning(
                        "Retrying %s after %s "
                        "(attempt %s/%s, delay %.2fs)",
                        function.__name__,
                        type(error).__name__,
                        attempt,
                        max_attempts,
                        delay
                    )

                    time.sleep(delay)

        return wrapper

    return decorator