from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, List, Optional

from open_event_sdk.event.model.common import V7Identity


@dataclass
class V7NotificationChatInfo:
    id: str = ""
    type: str = ""


@dataclass
class V7NotificationMessageInfo:
    id: str = ""
    type: str = ""
    content: Any = None
    mentions: List[Any] = field(default_factory=list)
    quote_msg_id: Optional[str] = None


@dataclass
class V7NotificationAppChatMessageCreateData:
    company_id: str = ""
    chat: V7NotificationChatInfo = field(default_factory=V7NotificationChatInfo)
    sender: V7Identity = field(default_factory=V7Identity)
    send_time: int = 0
    message: V7NotificationMessageInfo = field(default_factory=V7NotificationMessageInfo)


@dataclass
class V7NotificationAppChatCreateData:
    chat_id: str = ""
    creator: V7Identity = field(default_factory=V7Identity)
    company_id: str = ""


@dataclass
class V7NotificationAppGroupChatData:
    chat_id: str = ""
    company_id: str = ""
    operator: V7Identity = field(default_factory=V7Identity)


@dataclass
class V7NotificationAppGroupChatMemberUserData:
    chat_id: str = ""
    company_id: str = ""
    operator: V7Identity = field(default_factory=V7Identity)
    users: List[V7Identity] = field(default_factory=list)


@dataclass
class V7NotificationAppGroupChatMemberRobotData:
    chat_id: str = ""
    company_id: str = ""
    operator: V7Identity = field(default_factory=V7Identity)
