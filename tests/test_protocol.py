"""Tests for protocol module."""

from __future__ import annotations

from open_event_sdk.protocol.constants import (
    DEFAULT_ENDPOINT,
    DEFAULT_BASE_URL,
    DEFAULT_EVENT_PATH,
)
from open_event_sdk.protocol.messages import AckMessage, EventMessage, GoAwayMessage


class TestConstants:
    def test_default_endpoint(self) -> None:
        assert DEFAULT_ENDPOINT == DEFAULT_BASE_URL + DEFAULT_EVENT_PATH

    def test_base_url(self) -> None:
        assert DEFAULT_BASE_URL == "wss://openapi.wps.cn"


class TestMessages:
    def test_ack_message_defaults(self) -> None:
        ack = AckMessage()
        assert ack.type == "ack"
        assert ack.code == 200
        assert ack.msg == ""

    def test_event_message(self) -> None:
        msg = EventMessage(
            topic="kso.app_chat",
            operation="message.create",
            time=1234567890,
            nonce="abc123",
            signature="sig",
            encrypted_data="data",
        )
        assert msg.topic == "kso.app_chat"

    def test_goaway_message(self) -> None:
        msg = GoAwayMessage(
            type="goaway", reason="server_shutdown", reconnect_ms=5000
        )
        assert msg.reconnect_ms == 5000
