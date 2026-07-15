from __future__ import annotations

import asyncio
import json
import ssl
from typing import Any, Optional, Union
from urllib.parse import urlparse

import websockets
import websockets.asyncio.client

from open_event_sdk.core.errors import (
    AlreadyConnectedError,
    ClientClosedError,
    ClientError,
    HandlerNotSetError,
    ReconnectExceededError,
    ServerError,
    WsConnectionError,
)
from open_event_sdk.core.logger import DefaultLogger, LogLevel, Logger
from open_event_sdk.core.tls import resolve_tls_verify
from open_event_sdk.crypto.decrypt import decrypt
from open_event_sdk.crypto.signature import sign_for_websocket, verify_signature
from open_event_sdk.event.dispatcher import Dispatcher
from open_event_sdk.event.event import Event, build_event_code
from open_event_sdk.event.handler import HandlerFunc, Handler, invoke_handler
from open_event_sdk.protocol.constants import (
    DEFAULT_ACK_MODE,
    DEFAULT_AUTO_RECONNECT,
    DEFAULT_ENDPOINT,
    DEFAULT_EVENT_PATH,
    DEFAULT_PONG_TIMEOUT,
    DEFAULT_RECONNECT_BASE_INTERVAL,
    DEFAULT_RECONNECT_JITTER,
    DEFAULT_RECONNECT_MAX_INTERVAL,
    DEFAULT_RECONNECT_MAX_RETRY,
    DEFAULT_RECONNECT_MULTIPLIER,
    DEFAULT_WRITE_TIMEOUT,
    GOAWAY_REASON_CONNECTION_REPLACED,
    MESSAGE_TYPE_GOAWAY,
)
from open_event_sdk.protocol.messages import AckMessage
from open_event_sdk.ws.reconnect import ReconnectStrategy


def _build_ssl_context(tls_verify: bool) -> Optional[ssl.SSLContext]:
    """Build SSL context for WebSocket connect.

    Returns ``None`` when verification is enabled (use system defaults).
    Returns an insecure context when verification is disabled.
    """
    if tls_verify:
        return None
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


class Client:
    """WebSocket event client for WPS Open Platform."""

    def __init__(
        self,
        app_id: str,
        app_secret: str,
        *,
        handler: Optional[Union[Handler, HandlerFunc]] = None,
        dispatcher: Optional[Dispatcher] = None,
        endpoint: Optional[str] = None,
        base_url: Optional[str] = None,
        auto_reconnect: bool = DEFAULT_AUTO_RECONNECT,
        reconnect_base_interval: float = DEFAULT_RECONNECT_BASE_INTERVAL,
        reconnect_max_interval: float = DEFAULT_RECONNECT_MAX_INTERVAL,
        reconnect_multiplier: float = DEFAULT_RECONNECT_MULTIPLIER,
        reconnect_max_retry: int = DEFAULT_RECONNECT_MAX_RETRY,
        reconnect_jitter: float = DEFAULT_RECONNECT_JITTER,
        write_timeout: float = DEFAULT_WRITE_TIMEOUT,
        pong_timeout: float = DEFAULT_PONG_TIMEOUT,
        ack_mode: bool = DEFAULT_ACK_MODE,
        tls_verify: Optional[bool] = None,
        logger: Optional[Logger] = None,
        log_level: LogLevel = LogLevel.INFO,
    ) -> None:
        self._app_id = app_id
        self._app_secret = app_secret
        self._handler = handler
        self._dispatcher = dispatcher

        self._sign_path: Optional[str] = None
        if base_url is not None:
            trimmed = base_url.rstrip("/")
            self._endpoint = f"{trimmed}{DEFAULT_EVENT_PATH}"
            self._sign_path = DEFAULT_EVENT_PATH
        elif endpoint is not None:
            self._endpoint = endpoint
        else:
            self._endpoint = DEFAULT_ENDPOINT

        self._auto_reconnect = auto_reconnect
        self._reconnect_strategy = ReconnectStrategy(
            base_interval=reconnect_base_interval,
            max_interval=reconnect_max_interval,
            multiplier=reconnect_multiplier,
            max_retry=reconnect_max_retry,
            jitter=reconnect_jitter,
        )
        self._write_timeout = write_timeout
        self._pong_timeout = pong_timeout
        self._ack_mode = ack_mode
        # 默认跳过 TLS 校验；可通过参数或 OPEN_EVENT_TLS_VERIFY 开启
        self._tls_verify = resolve_tls_verify(tls_verify)

        self._logger: Logger = logger or DefaultLogger(log_level)

        self._ws: Optional[websockets.asyncio.client.ClientConnection] = None
        self._closed = False
        self._stop_event = asyncio.Event()
        self._received_goaway = False
        self._send_queue: asyncio.Queue[bytes] = asyncio.Queue(maxsize=256)

    def start(self) -> None:
        """Synchronous blocking start. Creates a new event loop internally."""
        asyncio.run(self.astart())

    async def astart(self) -> None:
        """Async start — core implementation."""
        if self._closed:
            raise ClientClosedError("client is closed")
        if self._handler is None and self._dispatcher is None:
            raise HandlerNotSetError("event handler or dispatcher not set")

        self._stop_event = asyncio.Event()

        try:
            await self._connect()
        except ClientError:
            raise
        except Exception as e:
            self._logger.error(f"connect failed: {e}")
            await self._disconnect()
            if self._auto_reconnect:
                await self._reconnect()
            else:
                raise

        await self._receive_loop()

    def stop(self) -> None:
        """Stop the client."""
        if self._closed:
            return
        self._closed = True
        self._stop_event.set()

    @property
    def is_connected(self) -> bool:
        return self._ws is not None and not self._closed

    async def _connect(self) -> None:
        if self._ws is not None:
            raise AlreadyConnectedError("websocket already connected")

        parsed = urlparse(self._endpoint)
        uri = self._sign_path
        if not uri:
            uri = parsed.path
            if parsed.query:
                uri = f"{uri}?{parsed.query}"

        headers = sign_for_websocket(self._app_id, self._app_secret, uri)
        if self._ack_mode:
            headers["X-Ack-Mode"] = "required"

        self._logger.debug(
            f"connecting to {self._endpoint}, ack_mode: {self._ack_mode}, "
            f"tls_verify: {self._tls_verify}"
        )

        connect_kwargs: dict[str, Any] = {
            "additional_headers": headers,
            "ping_interval": 20,
            "ping_timeout": self._pong_timeout,
            "close_timeout": self._write_timeout,
        }
        ssl_context = _build_ssl_context(self._tls_verify)
        if ssl_context is not None:
            connect_kwargs["ssl"] = ssl_context

        try:
            ws = await websockets.asyncio.client.connect(
                self._endpoint,
                **connect_kwargs,
            )
        except websockets.exceptions.InvalidStatusCode as e:
            status = e.status_code  # type: ignore[attr-defined]
            if status in (401, 403):
                raise ClientError(status, f"authentication failed (HTTP {status})")
            elif status == 429:
                raise ServerError(status, "too many connections")
            else:
                raise ServerError(status, f"unexpected status code: {status}")
        except Exception as e:
            raise WsConnectionError(f"dial failed: {e}") from e

        self._ws = ws
        self._received_goaway = False
        self._logger.info(f"connected to {self._endpoint}")

    async def _disconnect(self) -> None:
        if self._ws is None:
            return
        try:
            await self._ws.close()
        except Exception:
            pass
        self._ws = None
        self._logger.info("disconnected")

    async def _reconnect(self) -> None:
        self._reconnect_strategy.reset()

        while True:
            if self._reconnect_strategy.exceeded():
                raise ReconnectExceededError("max reconnect attempts exceeded")

            delay = self._reconnect_strategy.next_delay()
            self._logger.info(
                f"reconnecting in {delay:.1f}s, attempt {self._reconnect_strategy.retry_count}"
            )

            try:
                await asyncio.wait_for(
                    self._stop_event.wait(), timeout=delay
                )
                raise ClientClosedError("client is closed")
            except asyncio.TimeoutError:
                pass

            try:
                await self._connect()
                self._logger.info(
                    f"reconnected successfully after {self._reconnect_strategy.retry_count} attempts"
                )
                return
            except ClientError:
                raise
            except Exception as e:
                self._logger.error(f"reconnect failed: {e}")
                await self._disconnect()

    async def _receive_loop(self) -> None:
        while not self._closed:
            write_task = asyncio.create_task(self._write_loop())

            try:
                while not self._stop_event.is_set():
                    ws = self._ws
                    if ws is None:
                        self._logger.error("connection is nil, exiting receive loop")
                        return

                    try:
                        message = await ws.recv()
                    except websockets.exceptions.ConnectionClosed:
                        if self._received_goaway:
                            self._logger.debug("connection closed after goaway")
                        else:
                            self._logger.error("connection closed unexpectedly")
                        break
                    except Exception as e:
                        self._logger.error(f"read message failed: {e}")
                        break

                    if isinstance(message, bytes):
                        message = message.decode("utf-8", errors="replace")

                    asyncio.create_task(self._handle_message(message))
            finally:
                write_task.cancel()
                try:
                    await write_task
                except asyncio.CancelledError:
                    pass
                await self._disconnect()

            if not self._auto_reconnect or self._closed:
                return

            try:
                await self._reconnect()
            except Exception as e:
                self._logger.error(f"reconnect failed: {e}")
                return

    async def _write_loop(self) -> None:
        while True:
            data = await self._send_queue.get()
            ws = self._ws
            if ws is None:
                continue
            try:
                await asyncio.wait_for(ws.send(data), timeout=self._write_timeout)
            except Exception as e:
                self._logger.error(f"write message failed: {e}")

    async def _handle_message(self, raw: str) -> None:
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError as e:
            self._logger.error(f"unmarshal message failed: {e}")
            return

        msg_type = msg.get("type", "")
        if msg_type == MESSAGE_TYPE_GOAWAY:
            await self._handle_goaway(msg)
            return

        topic = msg.get("topic", "")
        operation = msg.get("operation", "")
        if not topic or not operation:
            self._logger.error(f"invalid event message: topic or operation is empty")
            return

        await self._handle_event(msg)

    async def _handle_event(self, msg: dict[str, Any]) -> None:
        topic = msg["topic"]
        operation = msg["operation"]
        time_val = msg.get("time", 0)
        nonce = msg.get("nonce", "")
        sig = msg.get("signature", "")
        encrypted_data = msg.get("encrypted_data", "")

        event_code = build_event_code(topic, operation)
        self._logger.debug(f"received event: event_code={event_code}")

        if not verify_signature(
            self._app_id, self._app_secret, topic, nonce, time_val, encrypted_data, sig
        ):
            self._logger.error("verify signature failed")
            return

        try:
            decrypted_data = decrypt(self._app_secret, encrypted_data, nonce)
        except Exception as e:
            self._logger.error(f"decrypt event data failed: {e}")
            return

        event = Event(
            topic=topic, operation=operation, time=time_val, data=decrypted_data
        )

        handle_err: Optional[Exception] = None
        try:
            if self._dispatcher is not None:
                await self._dispatcher.handle(event)
            elif self._handler is not None:
                await invoke_handler(self._handler, event)
        except Exception as e:
            handle_err = e

        if self._ack_mode:
            await self._send_ack(nonce, handle_err)

        if handle_err is not None:
            self._logger.error(f"handle event failed: {handle_err}")
        else:
            self._logger.debug(f"event handled: event_code={event_code}")

    async def _send_ack(self, nonce: str, err: Optional[Exception] = None) -> None:
        if not nonce:
            self._logger.warning("ack mode enabled but event nonce is empty, skip sending ack")
            return

        ack = AckMessage(nonce=nonce)

        if err is not None:
            ack.code = 500
            err_msg = str(err)
            if len(err_msg) > 256:
                err_msg = err_msg[:256] + "..."
            ack.msg = err_msg

        data = json.dumps({
            "type": ack.type,
            "nonce": ack.nonce,
            "code": ack.code,
            "msg": ack.msg,
        }).encode("utf-8")

        try:
            self._send_queue.put_nowait(data)
            self._logger.debug(f"ack queued, nonce: {nonce}, code: {ack.code}")
        except asyncio.QueueFull:
            self._logger.error(f"send queue full, ack dropped, nonce: {nonce}")

    async def _handle_goaway(self, msg: dict[str, Any]) -> None:
        reason = msg.get("reason", "")
        message = msg.get("message", "")
        reconnect_ms = msg.get("reconnect_ms", 0)

        self._logger.info(
            f"received goaway: reason={reason}, message={message}, reconnect_ms={reconnect_ms}"
        )

        self._received_goaway = True

        if reason == GOAWAY_REASON_CONNECTION_REPLACED:
            self._auto_reconnect = False
            self._logger.warning("connection replaced by another client, will not reconnect")
            return

        if reconnect_ms > 0:
            self._reconnect_strategy.base_interval = reconnect_ms / 1000.0
