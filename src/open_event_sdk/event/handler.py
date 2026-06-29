from __future__ import annotations

import asyncio
from typing import Any, Awaitable, Callable, Protocol, Union, runtime_checkable

from open_event_sdk.event.event import Event


@runtime_checkable
class Handler(Protocol):
    def handle(self, event: Event) -> Union[None, Awaitable[None]]: ...


HandlerFunc = Union[
    Callable[[Event], None],
    Callable[[Event], Awaitable[None]],
]


async def invoke_handler(handler: Any, event: Event) -> None:
    """Invoke a handler (sync or async) and await if needed."""
    if isinstance(handler, Handler):
        result = handler.handle(event)
    elif callable(handler):
        result = handler(event)
    else:
        raise TypeError(f"handler must be callable, got {type(handler)}")

    if asyncio.iscoroutine(result) or asyncio.isfuture(result):
        await result
