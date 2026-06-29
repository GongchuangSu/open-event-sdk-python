"""Basic example: receive all events with a single handler."""

from open_event_sdk import Client, Event


def handle_event(event: Event) -> None:
    print(f"received event: code={event.event_code}, data={event.data}")


client = Client(
    app_id="your_app_id",
    app_secret="your_app_secret",
    handler=handle_event,
)
client.start()
