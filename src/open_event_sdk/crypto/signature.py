from __future__ import annotations

import base64
import hashlib
import hmac as hmac_mod
from datetime import datetime, timezone
from typing import Optional


def hmac_sha256_hex(message: str, secret: str) -> str:
    return hmac_mod.new(
        secret.encode("utf-8"), message.encode("utf-8"), hashlib.sha256
    ).hexdigest()


def hmac_sha256_base64url(message: str, secret: str) -> str:
    digest = hmac_mod.new(
        secret.encode("utf-8"), message.encode("utf-8"), hashlib.sha256
    ).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


def sign_for_websocket(
    app_id: str, app_secret: str, uri: str, *, date: Optional[str] = None
) -> dict[str, str]:
    if date is None:
        now = datetime.now(timezone.utc)
        date = now.strftime("%a, %d %b %Y %H:%M:%S GMT")

    method = "GET"
    content_type = ""
    sha256_body = ""

    string_to_sign = f"KSO-1{method}{uri}{content_type}{date}{sha256_body}"
    signature = hmac_sha256_hex(string_to_sign, app_secret)

    return {
        "X-Kso-Date": date,
        "X-Kso-Authorization": f"KSO-1 {app_id}:{signature}",
    }


def verify_signature(
    access_key: str,
    secret_key: str,
    topic: str,
    nonce: str,
    time: int,
    encrypted_data: str,
    signature: str,
) -> bool:
    content = f"{access_key}:{topic}:{nonce}:{time}:{encrypted_data}"
    expected = hmac_sha256_base64url(content, secret_key)
    return hmac_mod.compare_digest(expected, signature)
