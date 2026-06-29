from __future__ import annotations

from dataclasses import dataclass


def build_event_code(topic: str, operation: str) -> str:
    return f"{topic}.{operation}"


@dataclass(frozen=True)
class Event:
    topic: str
    operation: str
    time: int
    data: str

    @property
    def event_code(self) -> str:
        return build_event_code(self.topic, self.operation)
