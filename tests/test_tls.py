"""Tests for TLS certificate verification configuration."""

from __future__ import annotations

import ssl

import pytest

from open_event_sdk.core.tls import resolve_tls_verify
from open_event_sdk.protocol.constants import ENV_TLS_VERIFY
from open_event_sdk.ws.client import Client, _build_ssl_context


@pytest.fixture(autouse=True)
def _clear_tls_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(ENV_TLS_VERIFY, raising=False)


class TestResolveTlsVerify:
    def test_default_false(self) -> None:
        assert resolve_tls_verify() is False

    def test_explicit_option(self) -> None:
        assert resolve_tls_verify(True) is True
        assert resolve_tls_verify(False) is False

    def test_option_overrides_env(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv(ENV_TLS_VERIFY, "true")
        assert resolve_tls_verify(False) is False

    def test_env_true(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv(ENV_TLS_VERIFY, "true")
        assert resolve_tls_verify() is True

        monkeypatch.setenv(ENV_TLS_VERIFY, "1")
        assert resolve_tls_verify() is True

    def test_env_other_values_false(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv(ENV_TLS_VERIFY, "false")
        assert resolve_tls_verify() is False

        monkeypatch.setenv(ENV_TLS_VERIFY, "0")
        assert resolve_tls_verify() is False


class TestBuildSslContext:
    def test_skip_verify(self) -> None:
        ctx = _build_ssl_context(False)
        assert ctx is not None
        assert ctx.verify_mode == ssl.CERT_NONE
        assert ctx.check_hostname is False

    def test_verify_enabled(self) -> None:
        assert _build_ssl_context(True) is None


class TestClientTlsVerify:
    def test_default_skip(self) -> None:
        client = Client("id", "secret", handler=lambda e: None)
        assert client._tls_verify is False

    def test_explicit_enable(self) -> None:
        client = Client("id", "secret", handler=lambda e: None, tls_verify=True)
        assert client._tls_verify is True

    def test_from_env(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv(ENV_TLS_VERIFY, "1")
        client = Client("id", "secret", handler=lambda e: None)
        assert client._tls_verify is True
