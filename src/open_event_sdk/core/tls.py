"""TLS certificate verification configuration."""

from __future__ import annotations

import os
from typing import Optional

from open_event_sdk.protocol.constants import DEFAULT_TLS_VERIFY, ENV_TLS_VERIFY


def resolve_tls_verify(tls_verify: Optional[bool] = None) -> bool:
    """Resolve whether to verify TLS certificates.

    Priority: explicit ``tls_verify`` > env ``OPEN_EVENT_TLS_VERIFY`` > default
    (``False``, skip verification).
    """
    if tls_verify is not None:
        return tls_verify

    env_value = os.environ.get(ENV_TLS_VERIFY)
    if env_value is not None:
        return env_value == "1" or env_value.lower() == "true"

    return DEFAULT_TLS_VERIFY
