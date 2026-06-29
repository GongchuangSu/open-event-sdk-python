"""Tests for crypto module — vectors extracted from Go SDK internal/kso/*_test.go."""

from __future__ import annotations

import pytest

from open_event_sdk.crypto.decrypt import decrypt, encrypt_for_test, md5_hex
from open_event_sdk.crypto.signature import (
    hmac_sha256_base64url,
    hmac_sha256_hex,
    sign_for_websocket,
    verify_signature,
)


class TestMd5:
    @pytest.mark.parametrize(
        "input_str, expected",
        [
            ("", "d41d8cd98f00b204e9800998ecf8427e"),
            ("hello", "5d41402abc4b2a76b9719d911017c592"),
            ("test_secret", "e989d46fdbc1c376c19a43aaf85227a4"),
        ],
    )
    def test_md5_vectors(self, input_str: str, expected: str) -> None:
        assert md5_hex(input_str) == expected


class TestHmacSha256:
    @pytest.mark.parametrize(
        "message, secret, expected",
        [
            ("test_message", "test_secret", "ZaIJF7XWibQHwbbgx6qd5AIh78SB_-WPJIXFHYIqzs4"),
            ("", "secret", "-eZuF5tnR65UEI-C-K3os8Jddv0wr95sOVgixTAZYWk"),
        ],
    )
    def test_hmac_sha256_base64url_vectors(
        self, message: str, secret: str, expected: str
    ) -> None:
        assert hmac_sha256_base64url(message, secret) == expected


class TestVerifySignature:
    def test_valid_signature(self) -> None:
        access_key = "test_access_key"
        secret_key = "test_secret_key"
        topic = "kso.drive.file"
        nonce = "1234567890123456"
        time = 1234567890
        encrypted_data = "encrypted_data_base64"

        content = f"{access_key}:{topic}:{nonce}:{time}:{encrypted_data}"
        correct_sig = hmac_sha256_base64url(content, secret_key)

        assert verify_signature(
            access_key, secret_key, topic, nonce, time, encrypted_data, correct_sig
        )

    def test_invalid_signature(self) -> None:
        assert not verify_signature(
            "test_access_key",
            "test_secret_key",
            "kso.drive.file",
            "1234567890123456",
            1234567890,
            "encrypted_data_base64",
            "invalid_signature",
        )

    def test_wrong_secret_key(self) -> None:
        access_key = "test_access_key"
        secret_key = "test_secret_key"
        topic = "kso.drive.file"
        nonce = "1234567890123456"
        time = 1234567890
        encrypted_data = "encrypted_data_base64"

        content = f"{access_key}:{topic}:{nonce}:{time}:{encrypted_data}"
        correct_sig = hmac_sha256_base64url(content, secret_key)

        assert not verify_signature(
            access_key, "wrong_secret", topic, nonce, time, encrypted_data, correct_sig
        )


class TestDecrypt:
    def test_round_trip(self) -> None:
        secret_key = "test_secret_key_1234"
        nonce = "1234567890123456"
        plain_text = "hello world"

        encrypted = encrypt_for_test(secret_key, plain_text, nonce)
        decrypted = decrypt(secret_key, encrypted, nonce)
        assert decrypted == plain_text

    def test_invalid_base64(self) -> None:
        with pytest.raises(Exception):
            decrypt("test_secret", "invalid_base64!!!", "1234567890123456")

    @pytest.mark.parametrize(
        "plain_text",
        [
            "hello",
            "1234567890123456",
            "this is a longer text that spans multiple blocks",
            '{"user_id":"123","name":"test"}',
        ],
        ids=["short", "exact_block", "multi_block", "json"],
    )
    def test_encrypt_decrypt_round_trip(self, plain_text: str) -> None:
        secret_key = "test_secret_key_1234"
        nonce = "1234567890123456"

        encrypted = encrypt_for_test(secret_key, plain_text, nonce)
        decrypted = decrypt(secret_key, encrypted, nonce)
        assert decrypted == plain_text


class TestSignForWebSocket:
    def test_deterministic_with_fixed_date(self) -> None:
        result1 = sign_for_websocket(
            "test_app_id", "test_app_secret", "/v1/test",
            date="Mon, 02 Jan 2006 15:04:05 GMT",
        )
        result2 = sign_for_websocket(
            "test_app_id", "test_app_secret", "/v1/test",
            date="Mon, 02 Jan 2006 15:04:05 GMT",
        )
        assert result1["X-Kso-Authorization"] == result2["X-Kso-Authorization"]

    def test_has_required_headers(self) -> None:
        result = sign_for_websocket("app_id", "app_secret", "/v7/event/ws")
        assert "X-Kso-Date" in result
        assert "X-Kso-Authorization" in result
        assert result["X-Kso-Authorization"].startswith("KSO-1 app_id:")

    def test_kso1_format_with_body(self) -> None:
        """Verify KSO-1 signature format matches Go SDK: KSO-1{method}{uri}{ct}{date}{sha256}."""
        date = "Mon, 02 Jan 2006 15:04:05 GMT"
        result = sign_for_websocket("myapp", "mysecret", "/v7/event/ws", date=date)

        string_to_sign = f"KSO-1GET/v7/event/ws{date}"
        expected_sig = hmac_sha256_hex(string_to_sign, "mysecret")
        assert result["X-Kso-Authorization"] == f"KSO-1 myapp:{expected_sig}"
