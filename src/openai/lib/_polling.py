from __future__ import annotations

from collections.abc import Mapping

__all__ = ("DEFAULT_POLL_INTERVAL_MS", "poll_interval_from_headers")

DEFAULT_POLL_INTERVAL_MS = 1000

# The largest interval a platform timer can accept; anything above it is not a
# usable wait, so it is treated like a missing hint rather than being trusted.
_MAX_POLL_INTERVAL_MS = 2_147_483_647


def poll_interval_from_headers(headers: Mapping[str, str], *, default: int = DEFAULT_POLL_INTERVAL_MS) -> int:
    """Use the server poll hint or the caller's default.

    A hint is honored only when it is a whole number of milliseconds within
    the timer range (0 through 2,147,483,647 ms). Anything else — negative,
    larger than the timer range, or not an integer — falls back to the
    default instead of being passed to sleep, so a malformed or out-of-range
    server hint can never make a polling helper spin without a delay or
    raise inside the sleep call.
    """
    raw = headers.get("openai-poll-after-ms")
    if raw is None:
        return default

    try:
        interval_ms = int(raw)
    except ValueError:
        return default

    if 0 <= interval_ms <= _MAX_POLL_INTERVAL_MS:
        return interval_ms
    return default
