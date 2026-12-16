"""Authenticated encryption for API credentials (AES-256-GCM).

The 32-byte master key lives outside the database: either in the environment
variable ``BAMT_MASTER_KEY`` (url-safe base64) or in a key file created with
0600 permissions (default ``~/.binance_amt_orderflow/master.key``). The database
only stores ``nonce || ciphertext+tag``. Associated data binds a ciphertext to
its purpose and record, so a ciphertext copied into another row fails to decrypt.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import os
import secrets
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

KEY_BYTES = 32
NONCE_BYTES = 12


class CredentialDecryptError(RuntimeError):
    pass


MIN_GENERATED_KEY_CHARS = 40


def _decode_key(raw: str) -> bytes:
    """Base64 (standard or url-safe) of exactly 32 bytes.

    Hosting platforms sometimes generate a random secret in another format. A long random
    value (>= 40 characters) that is not base64 of 32 bytes is stretched with SHA-256 so it
    still yields a full-strength 256-bit key; short values are refused.
    """
    raw = raw.strip()
    try:
        key = base64.urlsafe_b64decode(raw.encode())
    except (ValueError, binascii.Error):
        key = b""
    if len(key) == KEY_BYTES:
        return key
    if len(raw) >= MIN_GENERATED_KEY_CHARS:
        return hashlib.sha256(b"bamt-master-key-v1|" + raw.encode()).digest()
    raise ValueError("Master key must be base64 of exactly 32 bytes (or a random value of at least 40 characters).")


def load_or_create_master_key(key_file: Path) -> bytes:
    env = os.environ.get("BAMT_MASTER_KEY")
    if env:
        return _decode_key(env)
    key_file = Path(key_file)
    if key_file.exists():
        return _decode_key(key_file.read_text())
    key_file.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(key_file.parent, 0o700)
    except OSError:
        pass
    key = secrets.token_bytes(KEY_BYTES)
    # Create with restrictive permissions from the start.
    fd = os.open(str(key_file), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(base64.urlsafe_b64encode(key).decode())
    return key


class CredentialCipher:
    def __init__(self, key: bytes):
        if len(key) != KEY_BYTES:
            raise ValueError("AES-256-GCM requires a 32-byte key.")
        self._aead = AESGCM(key)

    def encrypt(self, plaintext: str, aad: str) -> bytes:
        nonce = secrets.token_bytes(NONCE_BYTES)
        return nonce + self._aead.encrypt(nonce, plaintext.encode(), aad.encode())

    def decrypt(self, blob: bytes, aad: str) -> str:
        if len(blob) <= NONCE_BYTES:
            raise CredentialDecryptError("Ciphertext is truncated.")
        try:
            return self._aead.decrypt(blob[:NONCE_BYTES], blob[NONCE_BYTES:], aad.encode()).decode()
        except InvalidTag as exc:
            raise CredentialDecryptError(
                "Stored credentials failed authentication (wrong master key or tampered data)."
            ) from exc


def mask_key(value: str) -> str:
    if not value:
        return ""
    if len(value) <= 8:
        return "*" * len(value)
    return f"{value[:4]}…{value[-4:]}"
