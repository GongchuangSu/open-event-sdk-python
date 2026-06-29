from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from open_event_sdk.event.model.common import V7Identity


class V7MessageType:
    TEXT = "text"
    RICH_TEXT = "rich_text"
    IMAGE = "image"
    FILE = "file"
    STICKER = "sticker"
    AUDIO = "audio"
    VIDEO = "video"
    LOCATION = "location"
    LINK = "link"
    MINI_APP = "mini_app"
    TEMPLATE = "template"
    SHARE_CHAT = "share_chat"


@dataclass
class V7ChatMessageMention:
    id: str = ""
    type: str = ""
    identity: Optional[V7Identity] = None


class V7ChatType:
    SINGLE = "single"
    GROUP = "group"
