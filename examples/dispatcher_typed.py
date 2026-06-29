"""Example: typed event dispatcher with on_v7_xxx methods."""

from open_event_sdk import Client, Dispatcher, LogLevel
from open_event_sdk.event.typed_event import (
    V7AppChatMessageCreateEvent,
    V7AppGroupChatMemberUserCreateEvent,
)


async def on_message(event: V7AppChatMessageCreateEvent) -> None:
    print(f"received message in chat {event.parsed_data.chat.id}")
    print(f"  sender: {event.parsed_data.sender.id}")
    print(f"  content: {event.parsed_data.message.content}")


async def on_user_join(event: V7AppGroupChatMemberUserCreateEvent) -> None:
    print(f"users joined chat {event.parsed_data.chat_id}")
    for user in event.parsed_data.users:
        print(f"  - {user.id} ({user.name})")


dispatcher = Dispatcher()
dispatcher.on_v7_app_chat_message_create(on_message)
dispatcher.on_v7_app_group_chat_member_user_create(on_user_join)

client = Client(
    app_id="your_app_id",
    app_secret="your_app_secret",
    dispatcher=dispatcher,
    log_level=LogLevel.DEBUG,
)
client.start()
