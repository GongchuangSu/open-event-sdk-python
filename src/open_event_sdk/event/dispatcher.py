from __future__ import annotations

import json
from typing import Any, Awaitable, Callable, Optional, Union

from open_event_sdk.event.event import Event
from open_event_sdk.event.handler import Handler, HandlerFunc, invoke_handler
from open_event_sdk.event.model.event_code import (
    EVENT_CODE_APP_CHAT_MESSAGE_CREATE,
    EVENT_CODE_APP_CHAT_CREATE,
    EVENT_CODE_APP_GROUP_CHAT_DELETE,
    EVENT_CODE_APP_GROUP_CHAT_MEMBER_USER_CREATE,
    EVENT_CODE_APP_GROUP_CHAT_MEMBER_USER_DELETE,
    EVENT_CODE_APP_GROUP_CHAT_MEMBER_ROBOT_CREATE,
    EVENT_CODE_APP_GROUP_CHAT_MEMBER_ROBOT_DELETE,
)
from open_event_sdk.event.model.im_event import (
    V7NotificationAppChatMessageCreateData,
    V7NotificationAppChatCreateData,
    V7NotificationAppGroupChatData,
    V7NotificationAppGroupChatMemberUserData,
    V7NotificationAppGroupChatMemberRobotData,
)
from open_event_sdk.event.typed_event import TypedEvent


class Dispatcher:
    def __init__(self) -> None:
        self._handlers: dict[str, Any] = {}
        self._fallback: Optional[Any] = None

    def register(self, event_code: str, handler: Handler) -> Dispatcher:
        self._handlers[event_code] = handler
        return self

    def register_func(self, event_code: str, fn: HandlerFunc) -> Dispatcher:
        self._handlers[event_code] = fn
        return self

    def register_fallback(self, handler: Handler) -> Dispatcher:
        self._fallback = handler
        return self

    def register_fallback_func(self, fn: HandlerFunc) -> Dispatcher:
        self._fallback = fn
        return self

    async def dispatch(self, event: Event) -> None:
        handler = self._handlers.get(event.event_code)
        if handler is not None:
            await invoke_handler(handler, event)
            return

        if self._fallback is not None:
            await invoke_handler(self._fallback, event)
            return

        raise RuntimeError(f"no handler registered for event_code: {event.event_code}")

    async def handle(self, event: Event) -> None:
        await self.dispatch(event)

    def has_handler(self, event_code: str) -> bool:
        return event_code in self._handlers

    def event_codes(self) -> list[str]:
        return list(self._handlers.keys())

    def _register_typed(
        self,
        event_code: str,
        data_type: type,
        fn: Any,
    ) -> Dispatcher:
        async def wrapper(event: Event) -> None:
            parsed_data = data_type(**json.loads(event.data))
            typed_event: TypedEvent[Any] = TypedEvent(
                topic=event.topic,
                operation=event.operation,
                time=event.time,
                data=event.data,
                parsed_data=parsed_data,
            )
            await invoke_handler(fn, typed_event)

        self._handlers[event_code] = wrapper
        return self

    def on_v7_app_chat_message_create(
        self,
        fn: Callable[..., Union[None, Awaitable[None]]],
    ) -> Dispatcher:
        return self._register_typed(
            EVENT_CODE_APP_CHAT_MESSAGE_CREATE,
            V7NotificationAppChatMessageCreateData,
            fn,
        )

    def on_v7_app_chat_create(
        self,
        fn: Callable[..., Union[None, Awaitable[None]]],
    ) -> Dispatcher:
        return self._register_typed(
            EVENT_CODE_APP_CHAT_CREATE,
            V7NotificationAppChatCreateData,
            fn,
        )

    def on_v7_app_group_chat_delete(
        self,
        fn: Callable[..., Union[None, Awaitable[None]]],
    ) -> Dispatcher:
        return self._register_typed(
            EVENT_CODE_APP_GROUP_CHAT_DELETE,
            V7NotificationAppGroupChatData,
            fn,
        )

    def on_v7_app_group_chat_member_user_create(
        self,
        fn: Callable[..., Union[None, Awaitable[None]]],
    ) -> Dispatcher:
        return self._register_typed(
            EVENT_CODE_APP_GROUP_CHAT_MEMBER_USER_CREATE,
            V7NotificationAppGroupChatMemberUserData,
            fn,
        )

    def on_v7_app_group_chat_member_user_delete(
        self,
        fn: Callable[..., Union[None, Awaitable[None]]],
    ) -> Dispatcher:
        return self._register_typed(
            EVENT_CODE_APP_GROUP_CHAT_MEMBER_USER_DELETE,
            V7NotificationAppGroupChatMemberUserData,
            fn,
        )

    def on_v7_app_group_chat_member_robot_create(
        self,
        fn: Callable[..., Union[None, Awaitable[None]]],
    ) -> Dispatcher:
        return self._register_typed(
            EVENT_CODE_APP_GROUP_CHAT_MEMBER_ROBOT_CREATE,
            V7NotificationAppGroupChatMemberRobotData,
            fn,
        )

    def on_v7_app_group_chat_member_robot_delete(
        self,
        fn: Callable[..., Union[None, Awaitable[None]]],
    ) -> Dispatcher:
        return self._register_typed(
            EVENT_CODE_APP_GROUP_CHAT_MEMBER_ROBOT_DELETE,
            V7NotificationAppGroupChatMemberRobotData,
            fn,
        )
