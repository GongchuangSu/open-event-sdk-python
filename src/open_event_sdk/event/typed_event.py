from __future__ import annotations

from dataclasses import dataclass
from typing import Awaitable, Callable, Generic, TypeVar, Union

from open_event_sdk.event.event import Event
from open_event_sdk.event.model.im_event import (
    V7NotificationAppChatMessageCreateData,
    V7NotificationAppChatCreateData,
    V7NotificationAppGroupChatData,
    V7NotificationAppGroupChatMemberUserData,
    V7NotificationAppGroupChatMemberRobotData,
)

T = TypeVar("T")


@dataclass(frozen=True)
class TypedEvent(Event, Generic[T]):
    parsed_data: T = None  # type: ignore[assignment]


TypedEventHandler = Union[
    Callable[[TypedEvent[T]], None],
    Callable[[TypedEvent[T]], Awaitable[None]],
]

V7AppChatMessageCreateEvent = TypedEvent[V7NotificationAppChatMessageCreateData]
V7AppChatMessageCreateHandler = Union[
    Callable[[V7AppChatMessageCreateEvent], None],
    Callable[[V7AppChatMessageCreateEvent], Awaitable[None]],
]

V7AppChatCreateEvent = TypedEvent[V7NotificationAppChatCreateData]
V7AppChatCreateHandler = Union[
    Callable[[V7AppChatCreateEvent], None],
    Callable[[V7AppChatCreateEvent], Awaitable[None]],
]

V7AppGroupChatDeleteEvent = TypedEvent[V7NotificationAppGroupChatData]
V7AppGroupChatDeleteHandler = Union[
    Callable[[V7AppGroupChatDeleteEvent], None],
    Callable[[V7AppGroupChatDeleteEvent], Awaitable[None]],
]

V7AppGroupChatMemberUserCreateEvent = TypedEvent[V7NotificationAppGroupChatMemberUserData]
V7AppGroupChatMemberUserCreateHandler = Union[
    Callable[[V7AppGroupChatMemberUserCreateEvent], None],
    Callable[[V7AppGroupChatMemberUserCreateEvent], Awaitable[None]],
]

V7AppGroupChatMemberUserDeleteEvent = TypedEvent[V7NotificationAppGroupChatMemberUserData]
V7AppGroupChatMemberUserDeleteHandler = Union[
    Callable[[V7AppGroupChatMemberUserDeleteEvent], None],
    Callable[[V7AppGroupChatMemberUserDeleteEvent], Awaitable[None]],
]

V7AppGroupChatMemberRobotCreateEvent = TypedEvent[V7NotificationAppGroupChatMemberRobotData]
V7AppGroupChatMemberRobotCreateHandler = Union[
    Callable[[V7AppGroupChatMemberRobotCreateEvent], None],
    Callable[[V7AppGroupChatMemberRobotCreateEvent], Awaitable[None]],
]

V7AppGroupChatMemberRobotDeleteEvent = TypedEvent[V7NotificationAppGroupChatMemberRobotData]
V7AppGroupChatMemberRobotDeleteHandler = Union[
    Callable[[V7AppGroupChatMemberRobotDeleteEvent], None],
    Callable[[V7AppGroupChatMemberRobotDeleteEvent], Awaitable[None]],
]
