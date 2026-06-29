from __future__ import annotations

import random


class ReconnectStrategy:
    """Exponential backoff with jitter, matching Go SDK behavior."""

    def __init__(
        self,
        base_interval: float = 1.0,
        max_interval: float = 60.0,
        multiplier: float = 2.0,
        max_retry: int = -1,
        jitter: float = 0.2,
    ) -> None:
        self.base_interval = base_interval
        self.max_interval = max_interval
        self.multiplier = multiplier
        self.max_retry = max_retry
        self.jitter = jitter
        self._current_interval = base_interval
        self._retry_count = 0

    def reset(self) -> None:
        self._current_interval = self.base_interval
        self._retry_count = 0

    def exceeded(self) -> bool:
        if self.max_retry < 0:
            return False
        return self._retry_count >= self.max_retry

    def next_delay(self) -> float:
        self._retry_count += 1
        delay = self._apply_jitter(self._current_interval)
        self._current_interval = min(
            self._current_interval * self.multiplier, self.max_interval
        )
        return delay

    @property
    def retry_count(self) -> int:
        return self._retry_count

    def _apply_jitter(self, interval: float) -> float:
        if self.jitter <= 0:
            return interval
        min_val = interval * (1 - self.jitter)
        max_val = interval * (1 + self.jitter)
        return min_val + random.random() * (max_val - min_val)
