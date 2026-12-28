from __future__ import annotations

import pytest

from openai.lib._polling import DEFAULT_POLL_INTERVAL_MS, poll_interval_from_headers


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (None, 1000),
        ("", 1000),
        ("2000", 2000),
        ("125", 125),
        ("0", 0),
        ("2147483647", 2147483647),
        ("-1", 1000),
        ("-500", 1000),
        ("2147483648", 1000),
        ("4294967296", 1000),
        ("12ms", 1000),
        ("abc", 1000),
        (" 2000", 2000),
    ],
    ids=[
        "missing",
        "empty",
        "hint",
        "small-hint",
        "zero",
        "max-interval",
        "negative",
        "negative-large",
        "overflow",
        "overflow-32-bit",
        "non-numeric-suffix",
        "non-numeric",
        "leading-space",
    ],
)
def test_poll_interval_from_headers(raw: str | None, expected: int) -> None:
    headers = {"openai-poll-after-ms": raw} if raw is not None else {}
    assert poll_interval_from_headers(headers) == expected


def test_poll_interval_from_headers_default_is_used_as_fallback() -> None:
    assert poll_interval_from_headers({"openai-poll-after-ms": "-1"}, default=5000) == 5000
    assert poll_interval_from_headers({}, default=5000) == 5000
    assert poll_interval_from_headers({"openai-poll-after-ms": "250"}, default=5000) == 250


def test_default_poll_interval_constant() -> None:
    assert DEFAULT_POLL_INTERVAL_MS == 1000
