"""Tests for event module."""

from __future__ import annotations

import pytest

from open_event_sdk.event.event import Event, build_event_code
from open_event_sdk.event.handler import invoke_handler
from open_event_sdk.event.dispatcher import Dispatcher


class TestEvent:
    def test_event_code(self) -> None:
        evt = Event(topic="kso.app_chat", operation="message.create", time=0, data="")
        assert evt.event_code == "kso.app_chat.message.create"

    def test_build_event_code(self) -> None:
        assert build_event_code("kso.drive", "file.create") == "kso.drive.file.create"


class TestHandler:
    @pytest.mark.asyncio
    async def test_invoke_sync_handler(self) -> None:
        called = False

        def handler(event: Event) -> None:
            nonlocal called
            called = True

        evt = Event(topic="t", operation="o", time=0, data="")
        await invoke_handler(handler, evt)
        assert called

    @pytest.mark.asyncio
    async def test_invoke_async_handler(self) -> None:
        called = False

        async def handler(event: Event) -> None:
            nonlocal called
            called = True

        evt = Event(topic="t", operation="o", time=0, data="")
        await invoke_handler(handler, evt)
        assert called

    @pytest.mark.asyncio
    async def test_invoke_handler_propagates_exception(self) -> None:
        def handler(event: Event) -> None:
            raise ValueError("test error")

        evt = Event(topic="t", operation="o", time=0, data="")
        with pytest.raises(ValueError, match="test error"):
            await invoke_handler(handler, evt)


class TestDispatcher:
    @pytest.mark.asyncio
    async def test_dispatch_to_registered_handler(self) -> None:
        received: list[Event] = []

        def handler(event: Event) -> None:
            received.append(event)

        d = Dispatcher()
        d.register_func("kso.app_chat.message.create", handler)

        evt = Event(
            topic="kso.app_chat", operation="message.create", time=0, data=""
        )
        await d.dispatch(evt)
        assert len(received) == 1

    @pytest.mark.asyncio
    async def test_dispatch_to_fallback(self) -> None:
        received: list[Event] = []

        def fallback(event: Event) -> None:
            received.append(event)

        d = Dispatcher()
        d.register_fallback_func(fallback)

        evt = Event(
            topic="kso.unknown", operation="test", time=0, data=""
        )
        await d.dispatch(evt)
        assert len(received) == 1

    @pytest.mark.asyncio
    async def test_dispatch_no_handler_raises(self) -> None:
        d = Dispatcher()
        evt = Event(topic="kso.app_chat", operation="test", time=0, data="")
        with pytest.raises(RuntimeError, match="no handler registered"):
            await d.dispatch(evt)

    def test_has_handler(self) -> None:
        d = Dispatcher()
        d.register_func("test.code", lambda e: None)
        assert d.has_handler("test.code")
        assert not d.has_handler("other.code")

    def test_event_codes(self) -> None:
        d = Dispatcher()
        d.register_func("a.b", lambda e: None)
        d.register_func("c.d", lambda e: None)
        codes = d.event_codes()
        assert sorted(codes) == ["a.b", "c.d"]

    @pytest.mark.asyncio
    async def test_on_v7_app_chat_message_create(self) -> None:
        import json

        received: list[object] = []

        def handler(event: object) -> None:
            received.append(event)

        d = Dispatcher()
        d.on_v7_app_chat_message_create(handler)

        data = json.dumps({
            "company_id": "c1",
            "chat": {"id": "chat1", "type": "single"},
            "sender": {"id": "u1", "type": "user"},
            "send_time": 1234567890,
            "message": {"id": "m1", "type": "text", "content": "hello"},
        })
        evt = Event(
            topic="kso.app_chat", operation="message.create", time=0, data=data
        )
        await d.dispatch(evt)
        assert len(received) == 1
