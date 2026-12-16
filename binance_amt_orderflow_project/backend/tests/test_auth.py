"""Login protection for hosted deployments."""
import base64
import os

import pytest
from fastapi.testclient import TestClient

from bamt.api.app import create_app
from bamt.security.auth import (COOKIE_NAME, SESSION_TTL_S, Authenticator, AuthConfigError, LoginThrottle,
                                authenticator_from_env)
from bamt.security.crypto import load_or_create_master_key
from bamt.services import AppContext
from tests.test_bot_api import FakeMarket

KEY = os.urandom(32)
PW = "correct horse battery"


def test_password_minimum_length():
    with pytest.raises(AuthConfigError):
        Authenticator("short", KEY)


def test_session_tokens_sign_expire_and_resist_tampering():
    a = Authenticator(PW, KEY)
    t = a.issue(now=1000)
    assert a.validate(t, now=1001)
    assert not a.validate(t, now=1000 + SESSION_TTL_S + 1)
    exp, nonce, sig = t.split(".")
    assert not a.validate(f"{int(exp) + 9999}.{nonce}.{sig}", now=1001)  # extended expiry
    assert not a.validate(t[:-1] + ("0" if t[-1] != "0" else "1"), now=1001)
    assert not a.validate(None) and not a.validate("garbage")
    # Changing the password or the master key invalidates existing sessions.
    assert not Authenticator(PW + "!", KEY).validate(t, now=1001)
    assert not Authenticator(PW, os.urandom(32)).validate(t, now=1001)


def test_password_check_and_throttle():
    a = Authenticator(PW, KEY)
    assert a.verify_password(PW) and not a.verify_password(PW.upper()) and not a.verify_password("")
    th = LoginThrottle()
    for _ in range(4):
        th.fail(0)
    assert th.check(0) == 0
    th.fail(0)
    assert th.check(0) == 30
    th.fail(0)
    assert th.check(0) == 60
    for _ in range(20):
        th.fail(0)
    assert th.check(0) == 900
    th.success()
    assert th.check(0) == 0


def test_require_auth_without_password_refuses_start(monkeypatch):
    monkeypatch.setenv("BAMT_REQUIRE_AUTH", "true")
    monkeypatch.delenv("BAMT_ADMIN_PASSWORD", raising=False)
    with pytest.raises(AuthConfigError):
        authenticator_from_env(KEY)
    monkeypatch.setenv("BAMT_ADMIN_PASSWORD", PW)
    assert authenticator_from_env(KEY).enabled


def test_local_default_has_no_login(monkeypatch):
    monkeypatch.delenv("BAMT_REQUIRE_AUTH", raising=False)
    monkeypatch.delenv("BAMT_ADMIN_PASSWORD", raising=False)
    assert not authenticator_from_env(KEY).enabled


def test_master_key_accepts_standard_base64_from_host(monkeypatch, tmp_path):
    raw = bytes(range(250, 256)) + os.urandom(26)  # makes '+' / '/' likely in standard base64
    monkeypatch.setenv("BAMT_MASTER_KEY", base64.b64encode(raw).decode())
    assert load_or_create_master_key(tmp_path / "unused.key") == raw


@pytest.fixture
def secured(settings, fake):
    ctx = AppContext(settings, transport=fake.transport(), market_factory=lambda cl, cb: FakeMarket(cl, cb),
                     configure_logging=False, authenticator=Authenticator(PW, KEY, cookie_secure=False))
    with TestClient(create_app(ctx=ctx)) as client:
        yield client


def test_api_requires_login_when_enabled(secured):
    assert secured.get("/api/health").status_code == 200
    assert secured.get("/api/auth/status").json() == {"auth_enabled": True, "authenticated": False}
    for method, path in (("get", "/api/overview"), ("get", "/api/connection"), ("post", "/api/bot/start"),
                         ("post", "/api/bot/emergency-stop"), ("delete", "/api/connection"), ("get", "/api/logs")):
        assert getattr(secured, method)(path).status_code == 401, path
    secured.cookies.set(COOKIE_NAME, "9999999999.abcd.deadbeef")
    assert secured.get("/api/overview").status_code == 401


def test_login_flow_cookie_flags_and_logout(secured):
    assert secured.post("/api/auth/login", json={"password": "wrong password!"}).status_code == 401
    r = secured.post("/api/auth/login", json={"password": PW})
    assert r.status_code == 200
    sc = r.headers["set-cookie"].lower()
    assert COOKIE_NAME in sc and "httponly" in sc and "samesite=strict" in sc
    assert secured.get("/api/overview").status_code == 200
    assert secured.get("/api/auth/status").json()["authenticated"] is True
    secured.post("/api/auth/logout")
    assert secured.get("/api/overview").status_code == 401
    audit = [e["action"] for e in secured.app.state.ctx.db.query("SELECT action FROM audit_log")]
    assert "login_failed" in audit and "login_ok" in audit
    assert PW not in str(secured.app.state.ctx.db.query("SELECT * FROM audit_log"))


def test_login_lockout_after_repeated_failures(secured):
    for _ in range(5):
        assert secured.post("/api/auth/login", json={"password": "nope nope nope"}).status_code == 401
    r = secured.post("/api/auth/login", json={"password": PW})  # even the right password waits
    assert r.status_code == 429 and "Try again" in r.json()["detail"]


def test_secure_cookie_flag_by_default():
    a = Authenticator(PW, KEY)
    assert a.cookie_kwargs()["secure"] is True and a.cookie_kwargs()["samesite"] == "strict"


def test_binance_451_explained(settings, fake):
    fake.fail_queue.append(("GET", "/fapi/v1/klines", (451, 0, "Service unavailable from a restricted location")))
    ctx = AppContext(settings, transport=fake.transport(), configure_logging=False)
    with TestClient(create_app(ctx=ctx)) as client:
        r = client.get("/api/analysis?symbol=BTCUSDT&interval=5m")
        assert r.status_code == 502 and "451" in r.json()["detail"]


def test_master_key_long_random_value_is_stretched_short_is_refused(monkeypatch, tmp_path):
    monkeypatch.setenv("BAMT_MASTER_KEY", "x" * 39)
    with pytest.raises(ValueError):
        load_or_create_master_key(tmp_path / "k")
    monkeypatch.setenv("BAMT_MASTER_KEY", "R4nd0m-host-generated-value!" * 2)
    k = load_or_create_master_key(tmp_path / "k")
    assert len(k) == 32 and k == load_or_create_master_key(tmp_path / "k")
