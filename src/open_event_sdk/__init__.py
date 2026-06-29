"""WPS Open Platform Event SDK for Python."""

from open_event_sdk.core.errors import (
    AlreadyConnectedError,
    ClientClosedError,
    ClientError,
    DecryptError,
    HandlerNotSetError,
    OpenEventError,
    ReconnectExceededError,
    ServerError,
    SignatureError,
    WsConnectionError,
)
from open_event_sdk.core.logger import DefaultLogger, LogLevel, Logger, NopLogger
from open_event_sdk.event.dispatcher import Dispatcher
from open_event_sdk.event.event import Event, build_event_code
from open_event_sdk.event.handler import Handler, HandlerFunc
from open_event_sdk.event.typed_event import (
    TypedEvent,
    V7AppChatCreateEvent,
    V7AppChatCreateHandler,
    V7AppChatMessageCreateEvent,
    V7AppChatMessageCreateHandler,
    V7AppGroupChatDeleteEvent,
    V7AppGroupChatDeleteHandler,
    V7AppGroupChatMemberRobotCreateEvent,
    V7AppGroupChatMemberRobotCreateHandler,
    V7AppGroupChatMemberRobotDeleteEvent,
    V7AppGroupChatMemberRobotDeleteHandler,
    V7AppGroupChatMemberUserCreateEvent,
    V7AppGroupChatMemberUserCreateHandler,
    V7AppGroupChatMemberUserDeleteEvent,
    V7AppGroupChatMemberUserDeleteHandler,
)
from open_event_sdk.ws.client import Client

__version__ = "0.1.0"

__all__ = [
    # Client
    "Client",
    # Event
    "Event",
    "build_event_code",
    # Handler & Dispatcher
    "Handler",
    "HandlerFunc",
    "Dispatcher",
    # Typed Events
    "TypedEvent",
    "V7AppChatMessageCreateEvent",
    "V7AppChatMessageCreateHandler",
    "V7AppChatCreateEvent",
    "V7AppChatCreateHandler",
    "V7AppGroupChatDeleteEvent",
    "V7AppGroupChatDeleteHandler",
    "V7AppGroupChatMemberUserCreateEvent",
    "V7AppGroupChatMemberUserCreateHandler",
    "V7AppGroupChatMemberUserDeleteEvent",
    "V7AppGroupChatMemberUserDeleteHandler",
    "V7AppGroupChatMemberRobotCreateEvent",
    "V7AppGroupChatMemberRobotCreateHandler",
    "V7AppGroupChatMemberRobotDeleteEvent",
    "V7AppGroupChatMemberRobotDeleteHandler",
    # Logger
    "Logger",
    "LogLevel",
    "DefaultLogger",
    "NopLogger",
    # Errors
    "OpenEventError",
    "ClientError",
    "ServerError",
    "SignatureError",
    "DecryptError",
    "WsConnectionError",
    "HandlerNotSetError",
    "ReconnectExceededError",
    "ClientClosedError",
    "AlreadyConnectedError",
]
