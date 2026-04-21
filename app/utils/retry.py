from __future__ import annotations

import functools
import time
from typing import Callable, TypeVar

F = TypeVar("F", bound=Callable)

_MAX_RETRIES = 4
_BASE_DELAY = 2.0


def is_daily_quota_error(e: Exception) -> bool:
    msg = str(e)
    return (
        "PerDay" in msg
        or "per_day" in msg.lower()
        or "free_tier_requests" in msg.lower()
        or "GenerateRequestsPerDay" in msg
    )


def is_quota_error(e: Exception) -> bool:
    if is_daily_quota_error(e):
        return False
    msg = str(e)
    return (
        "429" in msg
        or "503" in msg
        or "RESOURCE_EXHAUSTED" in msg
        or "UNAVAILABLE" in msg
        or "quota" in msg.lower()
        or "high demand" in msg.lower()
        or "rate_limit" in msg.lower()
    )


def with_retry(func: F) -> F:
    """지수 백오프 재시도. 일일 할당량 초과는 즉시 실패."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        last_exc: Exception | None = None
        for attempt in range(_MAX_RETRIES):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if is_daily_quota_error(e):
                    raise RuntimeError(
                        "일일 API 사용량을 초과했습니다. 내일 다시 시도하거나 유료 플랜으로 업그레이드하세요."
                    ) from e
                if not is_quota_error(e):
                    raise
                last_exc = e
                delay = _BASE_DELAY * (2**attempt)
                time.sleep(delay)
        raise RuntimeError(f"최대 재시도 횟수 초과: {last_exc}") from last_exc

    return wrapper  # type: ignore
