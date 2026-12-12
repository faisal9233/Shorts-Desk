"""Log redaction: secrets never reach log handlers, files, or the database log table."""

from __future__ import annotations

import logging
import re
import threading

_lock = threading.Lock()
_known_secrets: set[str] = set()

# Binance API keys/secrets are 64 alphanumeric characters. HMAC signatures are 64 hex chars.
_PATTERNS = [
    (re.compile(r"(signature=)[0-9a-fA-F]{16,}"), r"\1[REDACTED]"),
    (re.compile(r"(X-MBX-APIKEY['\"]?\s*[:=]\s*['\"]?)[A-Za-z0-9]{8,}"), r"\1[REDACTED]"),
    (re.compile(r"((?:api_?secret|secret|api_?key|apikey|listenKey)['\"]?\s*[:=]\s*['\"]?)[A-Za-z0-9_\-]{8,}", re.I), r"\1[REDACTED]"),
    (re.compile(r"\b[A-Za-z0-9]{64}\b"), "[REDACTED-64]"),
]


def register_secret(value: str | None) -> None:
    if value and len(value) >= 6:
        with _lock:
            _known_secrets.add(value)


def forget_secret(value: str | None) -> None:
    if value:
        with _lock:
            _known_secrets.discard(value)


def redact(text: str) -> str:
    if not text:
        return text
    with _lock:
        known = list(_known_secrets)
    for secret in known:
        if secret in text:
            text = text.replace(secret, "[REDACTED]")
    for pattern, repl in _PATTERNS:
        text = pattern.sub(repl, text)
    return text


class RedactingFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        try:
            message = record.getMessage()
        except Exception:  # pragma: no cover - malformed log call
            message = str(record.msg)
        record.msg = redact(message)
        record.args = ()
        if record.exc_text:
            record.exc_text = redact(record.exc_text)
        return True


def install_redaction(logger: logging.Logger | None = None) -> None:
    target = logger or logging.getLogger()
    flt = RedactingFilter()
    target.addFilter(flt)
    for handler in target.handlers:
        handler.addFilter(flt)
