from __future__ import annotations

from dataclasses import dataclass


class V7IdentityType:
    USER = "user"
    SP = "sp"
    APP = "app"
    UNKNOWN = "unknown"


@dataclass
class V7Identity:
    id: str = ""
    type: str = ""
    name: str = ""
    avatar: str = ""
    company_id: str = ""


@dataclass
class V7ExtendedAttribute:
    name: str = ""
    value: str = ""
