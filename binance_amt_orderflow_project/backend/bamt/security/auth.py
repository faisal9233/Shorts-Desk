"""Dashboard login for hosted deployments (e.g. Render).

Locally the API binds 127.0.0.1 and needs no login. When the app is reachable from the
internet, set ``BAMT_ADMIN_PASSWORD`` (and ``BAMT_REQUIRE_AUTH=true`` so a missing password
stops startup instead of leaving the API open).

Design
------
* One admin password, compared in constant time on SHA-256 digests.
* Session = stateless signed cookie ``bamt_session``: ``<expiry>.<nonce>.<hmac>``.
  The HMAC key is derived from the credential master key AND the password hash, so
  changing the password (or the master key) invalidates every existing session.
* Cookie: HttpOnly, SameSite=Strict, Secure (unless explicitly disabled for local tests),
  Path=/. SameSite=Strict means cross-site requests never carry it, which is the CSRF defence;
  all state-changing endpoints also take JSON bodies (no simple cross-site form posts).
* Brute force: after 5 failed attempts logins are refused for 30 s, doubling per further
  failure up to 15 min. Counters are global (the app has a single user), so a proxy's IP
  cannot be used to dodge them.
* Every success/failure is written to the audit log (never the submitted password).
"""

from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import time
from dataclasses import dataclass, field

COOKIE_NAME = "bamt_session"
SESSION_TTL_S = 12 * 3600
MIN_PASSWORD_LEN = 12
FREE_ATTEMPTS = 5
BASE_LOCKOUT_S = 30.0
MAX_LOCKOUT_S = 900.0


class AuthConfigError(RuntimeError):
    pass


@dataclass
class LoginThrottle:
    failures: int = 0
    locked_until: float = 0.0

    def check(self, now: float) -> float:
        """Seconds the caller must still wait (0 = may try)."""
        return max(0.0, self.locked_until - now)

    def fail(self, now: float) -> None:
        self.failures += 1
        if self.failures >= FREE_ATTEMPTS:
            extra = self.failures - FREE_ATTEMPTS
            self.locked_until = now + min(MAX_LOCKOUT_S, BASE_LOCKOUT_S * (2 ** extra))

    def success(self) -> None:
        self.failures, self.locked_until = 0, 0.0


@dataclass
class Authenticator:
    password: str | None
    master_key: bytes
    cookie_secure: bool = True
    throttle: LoginThrottle = field(default_factory=LoginThrottle)

    def __post_init__(self) -> None:
        if self.password is not None and len(self.password) < MIN_PASSWORD_LEN:
            raise AuthConfigError(f"BAMT_ADMIN_PASSWORD must be at least {MIN_PASSWORD_LEN} characters.")
        pw_digest = hashlib.sha256((self.password or "").encode()).digest()
        self._pw_digest = pw_digest
        self._key = hmac.new(self.master_key, b"bamt-session-v1|" + pw_digest, hashlib.sha256).digest()

    @property
    def enabled(self) -> bool:
        return self.password is not None

    def verify_password(self, candidate: str) -> bool:
        cand = hashlib.sha256((candidate or "").encode()).digest()
        return hmac.compare_digest(cand, self._pw_digest)

    def _sign(self, body: str) -> str:
        return hmac.new(self._key, body.encode(), hashlib.sha256).hexdigest()

    def issue(self, now: float | None = None) -> str:
        exp = int((now or time.time()) + SESSION_TTL_S)
        body = f"{exp}.{secrets.token_hex(8)}"
        return f"{body}.{self._sign(body)}"

    def validate(self, token: str | None, now: float | None = None) -> bool:
        if not token or token.count(".") != 2:
            return False
        exp_s, nonce, sig = token.split(".")
        body = f"{exp_s}.{nonce}"
        if not hmac.compare_digest(sig, self._sign(body)):
            return False
        try:
            return int(exp_s) > (now or time.time())
        except ValueError:
            return False

    def cookie_kwargs(self) -> dict:
        return {"key": COOKIE_NAME, "httponly": True, "samesite": "strict", "secure": self.cookie_secure,
                "path": "/", "max_age": SESSION_TTL_S}


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def authenticator_from_env(master_key: bytes) -> Authenticator:
    password = os.environ.get("BAMT_ADMIN_PASSWORD") or None
    if password is not None:
        password = password.strip() or None
    if _env_bool("BAMT_REQUIRE_AUTH", False) and password is None:
        raise AuthConfigError("BAMT_REQUIRE_AUTH is true but BAMT_ADMIN_PASSWORD is not set. Refusing to start "
                              "an internet-facing instance without a login.")
    return Authenticator(password, master_key, cookie_secure=_env_bool("BAMT_COOKIE_SECURE", True))


__all__ = ["Authenticator", "AuthConfigError", "COOKIE_NAME", "authenticator_from_env", "LoginThrottle"]
