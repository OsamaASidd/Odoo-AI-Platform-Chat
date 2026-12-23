"""Makes the short pass that tells the AI platform who is signed in here (ADR-002).

A pass is a JWT with the fixed algorithm EdDSA (Ed25519). The private key stays in this Odoo; the
platform has only the public key, so it can check a pass but never make one. No Odoo imports:
the platform's own tests run this file against its checker. Identical to the ERPNext app's
ai_platform_chat/passes.py on purpose — both host apps share this one file.
"""

from __future__ import annotations

import base64
import hashlib
import json
import secrets
import time

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

SECONDS = 60
CHECK_SUFFIX = "#check"  # a test pass for the portal; the platform never accepts it for a chat


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _key(private: str) -> Ed25519PrivateKey:
    return Ed25519PrivateKey.from_private_bytes(base64.urlsafe_b64decode(private + "=" * (-len(private) % 4)))


def new_keys() -> tuple[str, str]:
    """(private, public), each 32 bytes as 43 characters."""
    key = Ed25519PrivateKey.generate()
    return _b64(key.private_bytes_raw()), _b64(key.public_key().public_bytes_raw())


def sign(private: str, issuer: str, app: str, person: str) -> str:
    """A pass for `person`, for one app of the platform, for one minute and one use."""
    key, now = _key(private), int(time.time())
    kid = hashlib.sha256(key.public_key().public_bytes_raw()).hexdigest()[:16]
    head = {"alg": "EdDSA", "typ": "JWT", "kid": kid}
    claims = {
        "iss": issuer,
        "aud": app,
        "sub": person,
        "iat": now,
        "exp": now + SECONDS,
        "jti": secrets.token_urlsafe(16),
    }
    text = ".".join(_b64(json.dumps(part, separators=(",", ":")).encode()) for part in (head, claims))
    return f"{text}.{_b64(key.sign(text.encode()))}"
