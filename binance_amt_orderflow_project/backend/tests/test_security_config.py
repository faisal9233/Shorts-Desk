import logging
import os
import stat

import pytest

from bamt.config import DemoOnlyViolation, Settings, assert_archive_url, assert_demo_url, enforce_demo_only_env
from bamt.db import Database
from bamt.security.crypto import CredentialCipher, CredentialDecryptError, load_or_create_master_key, mask_key
from bamt.security.redaction import RedactingFilter, redact, register_secret


@pytest.mark.parametrize("url", [
    "https://fapi.binance.com/fapi/v1/order", "wss://fstream.binance.com/ws", "https://api.binance.com/api/v3/order",
    "https://testnet.binancefuture.com/fapi/v1/order", "http://demo-fapi.binance.com/fapi/v1/ping",
    "https://evil.example.com/demo-fapi.binance.com", "https://demo-fapi.binance.com.evil.com/x",
    "https://user:pw@demo-fapi.binance.com/x",
])
def test_non_demo_urls_rejected(url):
    with pytest.raises(DemoOnlyViolation):
        assert_demo_url(url)


def test_demo_urls_allowed():
    assert assert_demo_url("https://demo-fapi.binance.com/fapi/v1/ping")
    assert assert_demo_url("wss://demo-fstream.binance.com/stream?streams=btcusdt@aggTrade")


def test_archive_guard():
    assert assert_archive_url("https://data.binance.vision/data/futures/um/x.zip")
    with pytest.raises(DemoOnlyViolation):
        assert_archive_url("https://fapi.binance.com/fapi/v1/klines")


def test_demo_only_cannot_be_disabled(monkeypatch):
    monkeypatch.setenv("DEMO_ONLY", "false")
    with pytest.raises(DemoOnlyViolation):
        enforce_demo_only_env()


def test_production_base_url_env_rejected(monkeypatch):
    monkeypatch.delenv("DEMO_ONLY", raising=False)
    monkeypatch.setenv("BINANCE_REST_BASE", "https://fapi.binance.com")
    with pytest.raises(DemoOnlyViolation):
        enforce_demo_only_env()


def test_settings_reject_production(tmp_path):
    with pytest.raises(DemoOnlyViolation):
        Settings(data_dir=tmp_path, rest_base="https://fapi.binance.com")


def test_encryption_roundtrip_and_tamper(tmp_path, monkeypatch):
    monkeypatch.delenv("BAMT_MASTER_KEY", raising=False)
    kf = tmp_path / "k" / "master.key"
    key = load_or_create_master_key(kf)
    assert stat.S_IMODE(os.stat(kf).st_mode) == 0o600
    assert load_or_create_master_key(kf) == key
    c = CredentialCipher(key)
    blob = c.encrypt("my-secret-value", "aad1")
    assert b"my-secret-value" not in blob
    assert c.decrypt(blob, "aad1") == "my-secret-value"
    with pytest.raises(CredentialDecryptError):
        c.decrypt(blob, "aad2")
    tampered = blob[:-1] + bytes([blob[-1] ^ 1])
    with pytest.raises(CredentialDecryptError):
        c.decrypt(tampered, "aad1")
    with pytest.raises(CredentialDecryptError):
        CredentialCipher(os.urandom(32)).decrypt(blob, "aad1")


def test_mask_key():
    assert mask_key("ABCDEFGHIJKLMNOP") == "ABCD…MNOP"
    assert "EFGH" not in mask_key("ABCDEFGHIJKLMNOP")


def test_redaction():
    s = "Z" * 20 + "secretpart" + "Q" * 20
    register_secret(s)
    out = redact(f"failed with key {s} and signature=abcdef0123456789abcdef X-MBX-APIKEY: abcdefgh12345678")
    assert s not in out and "abcdef0123456789abcdef" not in out and "abcdefgh12345678" not in out
    assert "api_secret=[REDACTED]" in redact("api_secret=hunter2hunter2")


def test_logging_filter_redacts(caplog):
    s = "K" * 40 + "uniquevalue"
    register_secret(s)
    logger = logging.getLogger("bamt.test.redact")
    logger.addFilter(RedactingFilter())
    with caplog.at_level(logging.INFO, logger="bamt.test.redact"):
        logger.info("credential %s", s)
    assert s not in caplog.text


def test_db_log_and_audit_redacted(tmp_path):
    db = Database(tmp_path / "x.db")
    s = "P" * 30 + "dbsecret" + "P" * 26
    register_secret(s)
    db.log("ERROR", "t", f"oops {s}")
    db.audit("x", {"note": s})
    dump = str(db.query("SELECT * FROM logs")) + str(db.query("SELECT * FROM audit_log"))
    assert s not in dump


def test_db_recovery_from_corruption(tmp_path):
    p = tmp_path / "bamt.sqlite3"
    db = Database(p)
    db.set_setting("x", 1)
    db.close()
    p.write_bytes(b"this is not a sqlite database" * 100)
    db2 = Database(p)
    assert db2.recovered_from is not None
    assert os.path.exists(db2.recovered_from)
    assert db2.get_setting("x") is None
    db2.set_setting("y", 2)
    assert db2.get_setting("y") == 2


def test_db_order_intent_is_idempotent(tmp_path):
    db = Database(tmp_path / "o.db")
    assert db.insert_order_intent("bamt-abc", "BTCUSDT", "BUY", "MARKET", "entry", 0.01, None)
    assert not db.insert_order_intent("bamt-abc", "BTCUSDT", "BUY", "MARKET", "entry", 0.01, None)


def test_db_credentials_delete(tmp_path):
    db = Database(tmp_path / "c.db")
    db.save_credentials("AB…CD", b"\x01" * 40, b"\x02" * 40)
    assert db.load_credentials()
    db.delete_credentials()
    assert db.load_credentials() is None
