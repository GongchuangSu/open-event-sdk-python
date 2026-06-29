from __future__ import annotations

from dataclasses import dataclass


@dataclass
class EventMessage:
    topic: str = ""
    operation: str = ""
    time: int = 0
    nonce: str = ""
    signature: str = ""
    encrypted_data: str = ""


@dataclass
class GoAwayMessage:
    type: str = ""
    reason: str = ""
    message: str = ""
    reconnect_ms: int = 0


@dataclass
class AckMessage:
    type: str = "ack"
    nonce: str = ""
    code: int = 200
    msg: str = ""
