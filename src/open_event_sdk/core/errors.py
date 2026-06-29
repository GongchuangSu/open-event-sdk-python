from __future__ import annotations

from dataclasses import dataclass


class OpenEventError(Exception):
    pass


@dataclass
class ClientError(OpenEventError):
    code: int = 0
    message: str = ""

    def __post_init__(self) -> None:
        super().__init__(self.message)

    def __str__(self) -> str:
        return self.message


@dataclass
class ServerError(OpenEventError):
    code: int = 0
    message: str = ""

    def __post_init__(self) -> None:
        super().__init__(self.message)

    def __str__(self) -> str:
        return self.message


class SignatureError(OpenEventError):
    pass


class DecryptError(OpenEventError):
    pass


class WsConnectionError(OpenEventError):
    pass


class HandlerNotSetError(OpenEventError):
    pass


class ReconnectExceededError(OpenEventError):
    pass


class ClientClosedError(OpenEventError):
    pass


class AlreadyConnectedError(OpenEventError):
    pass
