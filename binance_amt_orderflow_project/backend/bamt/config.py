"""Application configuration and the immutable DEMO-ONLY guard.

DEMO_ONLY is a module constant, not a setting. If the environment tries to turn it
off (``DEMO_ONLY=false``) the application refuses to start. Every outbound Binance
URL passes through :func:`assert_demo_url`, which only accepts the official
USDⓈ-M Futures demo hosts.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

DEMO_ONLY: bool = True

DEMO_REST_BASE = "https://demo-fapi.binance.com"
DEMO_WS_BASE = "wss://demo-fstream.binance.com"

# Hosts that may receive authenticated (signed) requests or market streams.
DEMO_HOSTS = frozenset({"demo-fapi.binance.com", "demo-fstream.binance.com"})

# Public, read-only historical archive. It never receives credentials or orders;
# the archive client has no signing capability at all (see binance/archive.py).
ARCHIVE_HOST = "data.binance.vision"

# Known production or non-demo trading hosts. Listed explicitly so the rejection
# message is clear; anything not in DEMO_HOSTS is rejected anyway.
BLOCKED_HOSTS = frozenset(
    {
        "fapi.binance.com",
        "fstream.binance.com",
        "dapi.binance.com",
        "dstream.binance.com",
        "api.binance.com",
        "api1.binance.com",
        "api2.binance.com",
        "api3.binance.com",
        "api4.binance.com",
        "stream.binance.com",
        "ws-api.binance.com",
        "ws-fapi.binance.com",
        "papi.binance.com",
        "eapi.binance.com",
        "testnet.binancefuture.com",
        "stream.binancefuture.com",
    }
)


class DemoOnlyViolation(RuntimeError):
    """Raised whenever something tries to reach a non-demo trading endpoint."""


def assert_demo_url(url: str) -> str:
    """Return ``url`` unchanged if it targets an official demo host, else raise."""
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if parsed.scheme not in ("https", "wss"):
        raise DemoOnlyViolation(f"Refusing non-TLS URL scheme '{parsed.scheme}'.")
    if host in BLOCKED_HOSTS:
        raise DemoOnlyViolation(
            f"Production/non-demo Binance host '{host}' is blocked. This application is DEMO ONLY."
        )
    if host not in DEMO_HOSTS:
        raise DemoOnlyViolation(f"Host '{host}' is not an allowed Binance demo host.")
    if parsed.username or parsed.password:
        raise DemoOnlyViolation("URLs with embedded credentials are not allowed.")
    return url


def assert_archive_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme != "https" or (parsed.hostname or "").lower() != ARCHIVE_HOST:
        raise DemoOnlyViolation(f"Archive downloads may only use https://{ARCHIVE_HOST}.")
    return url


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def enforce_demo_only_env() -> None:
    """Refuse to start if the environment tries to disable DEMO_ONLY or point at production."""
    raw = os.environ.get("DEMO_ONLY")
    if raw is not None and raw.strip().lower() not in ("1", "true", "yes", "on"):
        raise DemoOnlyViolation(
            "DEMO_ONLY cannot be disabled. This build has no live-trading mode."
        )
    for name in ("BINANCE_REST_BASE", "BINANCE_WS_BASE"):
        value = os.environ.get(name)
        if value:
            assert_demo_url(value)


def default_data_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "data"


def default_key_file() -> Path:
    # Outside the project tree and outside the database directory by default.
    return Path.home() / ".binance_amt_orderflow" / "master.key"


@dataclass
class Settings:
    data_dir: Path = field(default_factory=default_data_dir)
    db_path: Path | None = None
    key_file: Path = field(default_factory=default_key_file)
    rest_base: str = DEMO_REST_BASE
    ws_base: str = DEMO_WS_BASE
    archive_enabled: bool = True
    recv_window_ms: int = 5000
    host: str = "127.0.0.1"
    port: int = 8000
    log_level: str = "INFO"
    # True on hosts whose disk is wiped on restart (e.g. Render free plan); shown in the UI.
    ephemeral_storage: bool = False

    def __post_init__(self) -> None:
        assert_demo_url(self.rest_base)
        assert_demo_url(self.ws_base)
        self.data_dir = Path(self.data_dir)
        if self.db_path is None:
            self.db_path = self.data_dir / "bamt.sqlite3"
        self.db_path = Path(self.db_path)
        self.key_file = Path(self.key_file)

    @property
    def demo_only(self) -> bool:  # always True; exposed for the UI badge
        return DEMO_ONLY


def load_settings() -> Settings:
    enforce_demo_only_env()
    kwargs: dict = {}
    if os.environ.get("BAMT_DATA_DIR"):
        kwargs["data_dir"] = Path(os.environ["BAMT_DATA_DIR"])
    if os.environ.get("BAMT_DB_PATH"):
        kwargs["db_path"] = Path(os.environ["BAMT_DB_PATH"])
    if os.environ.get("BAMT_KEY_FILE"):
        kwargs["key_file"] = Path(os.environ["BAMT_KEY_FILE"])
    if os.environ.get("BINANCE_REST_BASE"):
        kwargs["rest_base"] = os.environ["BINANCE_REST_BASE"]
    if os.environ.get("BINANCE_WS_BASE"):
        kwargs["ws_base"] = os.environ["BINANCE_WS_BASE"]
    kwargs["archive_enabled"] = _env_bool("BAMT_ARCHIVE_ENABLED", True)
    if os.environ.get("BAMT_RECV_WINDOW_MS"):
        kwargs["recv_window_ms"] = int(os.environ["BAMT_RECV_WINDOW_MS"])
    if os.environ.get("BAMT_HOST"):
        kwargs["host"] = os.environ["BAMT_HOST"]
    if os.environ.get("BAMT_PORT"):
        kwargs["port"] = int(os.environ["BAMT_PORT"])
    kwargs["ephemeral_storage"] = _env_bool("BAMT_EPHEMERAL_STORAGE", False)
    if os.environ.get("BAMT_LOG_LEVEL"):
        kwargs["log_level"] = os.environ["BAMT_LOG_LEVEL"]
    return Settings(**kwargs)
