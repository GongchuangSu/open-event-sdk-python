"""Example: async start for use with existing event loops (e.g. uvicorn, Jupyter)."""

import asyncio
import signal

from open_event_sdk import Client, Event, LogLevel


async def handle_event(event: Event) -> None:
    print(f"[async] event_code={event.event_code}")


async def main() -> None:
    client = Client(
        app_id="your_app_id",
        app_secret="your_app_secret",
        handler=handle_event,
        log_level=LogLevel.DEBUG,
    )

    loop = asyncio.get_event_loop()
    loop.add_signal_handler(signal.SIGINT, client.stop)
    loop.add_signal_handler(signal.SIGTERM, client.stop)

    await client.astart()


asyncio.run(main())
