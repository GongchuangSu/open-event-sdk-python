"""Tests for reconnect strategy."""

from __future__ import annotations

from open_event_sdk.ws.reconnect import ReconnectStrategy


class TestReconnectStrategy:
    def test_default_values(self) -> None:
        s = ReconnectStrategy()
        assert s.base_interval == 1.0
        assert s.max_interval == 60.0
        assert not s.exceeded()

    def test_exponential_backoff(self) -> None:
        s = ReconnectStrategy(base_interval=1.0, multiplier=2.0, jitter=0.0)
        d1 = s.next_delay()
        d2 = s.next_delay()
        d3 = s.next_delay()

        assert d1 == 1.0
        assert d2 == 2.0
        assert d3 == 4.0

    def test_max_interval_cap(self) -> None:
        s = ReconnectStrategy(
            base_interval=30.0, max_interval=60.0, multiplier=2.0, jitter=0.0
        )
        _ = s.next_delay()
        d2 = s.next_delay()
        assert d2 == 60.0

    def test_exceeded_with_max_retry(self) -> None:
        s = ReconnectStrategy(max_retry=2, jitter=0.0)
        assert not s.exceeded()
        s.next_delay()
        assert not s.exceeded()
        s.next_delay()
        assert s.exceeded()

    def test_infinite_retry(self) -> None:
        s = ReconnectStrategy(max_retry=-1, jitter=0.0)
        for _ in range(100):
            s.next_delay()
        assert not s.exceeded()

    def test_reset(self) -> None:
        s = ReconnectStrategy(max_retry=2, jitter=0.0)
        s.next_delay()
        s.next_delay()
        assert s.exceeded()
        s.reset()
        assert not s.exceeded()
        assert s.retry_count == 0

    def test_jitter_range(self) -> None:
        s = ReconnectStrategy(base_interval=10.0, jitter=0.2)
        for _ in range(50):
            s.reset()
            delay = s.next_delay()
            assert 8.0 <= delay <= 12.0
