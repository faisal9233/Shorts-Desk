"""SQLite persistence with an append-only audit trail.

SQLite (WAL mode) is used because it is free, needs no server, and is enough for a
single-user research and demo-trading workstation. All writes go through one
lock-protected connection. On startup ``PRAGMA integrity_check`` runs; a corrupt
file is moved aside (never deleted) and a fresh schema is created.
"""

from __future__ import annotations

import json
import shutil
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any, Iterable

from .security.redaction import redact

SCHEMA_VERSION = 1

SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS credentials (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    api_key_masked TEXT NOT NULL,
    api_key_enc BLOB NOT NULL,
    api_secret_enc BLOB NOT NULL,
    environment TEXT NOT NULL DEFAULT 'demo',
    created_at REAL NOT NULL,
    verified_at REAL
);
CREATE TABLE IF NOT EXISTS connection_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL, event TEXT NOT NULL, detail TEXT
);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL, updated_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS strategy_configs (
    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE, config TEXT NOT NULL,
    created_at REAL NOT NULL, updated_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS signals (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL, symbol TEXT NOT NULL,
    strategy TEXT, decision TEXT NOT NULL, side TEXT, explanation TEXT NOT NULL, mode TEXT
);
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL, client_order_id TEXT NOT NULL UNIQUE,
    exchange_order_id TEXT, symbol TEXT NOT NULL, side TEXT NOT NULL, type TEXT NOT NULL,
    purpose TEXT NOT NULL, qty REAL, price REAL, status TEXT NOT NULL, executed_qty REAL,
    avg_price REAL, response TEXT, updated_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS trades (
    id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT NOT NULL, strategy TEXT, side TEXT NOT NULL,
    qty REAL NOT NULL, entry_price REAL NOT NULL, exit_price REAL, stop_price REAL, tp_price REAL,
    entry_ts REAL NOT NULL, exit_ts REAL, pnl REAL, fees REAL, exit_reason TEXT, status TEXT NOT NULL,
    entry_client_order_id TEXT, explanation TEXT
);
CREATE TABLE IF NOT EXISTS position_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL, payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS risk_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL, event TEXT NOT NULL, severity TEXT NOT NULL, detail TEXT
);
CREATE TABLE IF NOT EXISTS backtests (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL, name TEXT, status TEXT NOT NULL,
    config TEXT NOT NULL, result TEXT, error TEXT
);
CREATE TABLE IF NOT EXISTS performance_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL, payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL, level TEXT NOT NULL, source TEXT NOT NULL, message TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL, detail TEXT
);
CREATE TABLE IF NOT EXISTS candles (
    symbol TEXT NOT NULL, interval TEXT NOT NULL, open_time INTEGER NOT NULL, open REAL, high REAL,
    low REAL, close REAL, volume REAL, close_time INTEGER, quote_volume REAL, trades INTEGER,
    taker_buy_volume REAL, source TEXT NOT NULL,
    PRIMARY KEY (symbol, interval, open_time)
);
CREATE TABLE IF NOT EXISTS funding_rates (
    symbol TEXT NOT NULL, funding_time INTEGER NOT NULL, rate REAL NOT NULL, PRIMARY KEY (symbol, funding_time)
);
CREATE INDEX IF NOT EXISTS idx_signals_ts ON signals(ts);
CREATE INDEX IF NOT EXISTS idx_logs_ts ON logs(ts);
CREATE INDEX IF NOT EXISTS idx_trades_entry ON trades(entry_ts);
"""


def _dumps(value: Any) -> str:
    return json.dumps(value, default=str, separators=(",", ":"))


class Database:
    def __init__(self, path: Path | str):
        self.path = Path(path)
        self.recovered_from: str | None = None
        self._lock = threading.RLock()
        if str(self.path) != ":memory:":
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self._check_and_recover()
        self._conn = sqlite3.connect(str(self.path), check_same_thread=False, isolation_level=None)
        self._conn.row_factory = sqlite3.Row
        if str(self.path) != ":memory:":
            self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._conn.executescript(SCHEMA)
        self._conn.execute(
            "INSERT OR IGNORE INTO meta(key, value) VALUES ('schema_version', ?)", (str(SCHEMA_VERSION),)
        )

    # ------------------------------------------------------------------ recovery
    def _check_and_recover(self) -> None:
        if not self.path.exists():
            return
        ok = False
        try:
            conn = sqlite3.connect(str(self.path))
            try:
                row = conn.execute("PRAGMA integrity_check").fetchone()
                ok = bool(row) and row[0] == "ok"
            finally:
                conn.close()
        except sqlite3.DatabaseError:
            ok = False
        if not ok:
            backup = self.path.with_suffix(f".corrupt-{int(time.time())}")
            shutil.move(str(self.path), str(backup))
            for suffix in ("-wal", "-shm"):
                side = Path(str(self.path) + suffix)
                if side.exists():
                    shutil.move(str(side), str(backup) + suffix)
            self.recovered_from = str(backup)

    # ------------------------------------------------------------------ helpers
    def execute(self, sql: str, params: Iterable[Any] = ()) -> sqlite3.Cursor:
        with self._lock:
            return self._conn.execute(sql, tuple(params))

    def query(self, sql: str, params: Iterable[Any] = ()) -> list[dict]:
        with self._lock:
            rows = self._conn.execute(sql, tuple(params)).fetchall()
        return [dict(r) for r in rows]

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    # ------------------------------------------------------------------ settings
    def get_setting(self, key: str, default: Any = None) -> Any:
        rows = self.query("SELECT value FROM settings WHERE key=?", (key,))
        return json.loads(rows[0]["value"]) if rows else default

    def set_setting(self, key: str, value: Any) -> None:
        self.execute(
            "INSERT INTO settings(key, value, updated_at) VALUES (?,?,?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at",
            (key, _dumps(value), time.time()),
        )

    # ------------------------------------------------------------------ credentials
    def save_credentials(self, masked: str, key_enc: bytes, secret_enc: bytes) -> None:
        self.execute(
            "INSERT INTO credentials(id, api_key_masked, api_key_enc, api_secret_enc, environment, created_at) "
            "VALUES (1,?,?,?,'demo',?) ON CONFLICT(id) DO UPDATE SET api_key_masked=excluded.api_key_masked, "
            "api_key_enc=excluded.api_key_enc, api_secret_enc=excluded.api_secret_enc, created_at=excluded.created_at, verified_at=NULL",
            (masked, key_enc, secret_enc, time.time()),
        )

    def mark_credentials_verified(self) -> None:
        self.execute("UPDATE credentials SET verified_at=? WHERE id=1", (time.time(),))

    def load_credentials(self) -> dict | None:
        rows = self.query("SELECT * FROM credentials WHERE id=1")
        return rows[0] if rows else None

    def delete_credentials(self) -> None:
        self.execute("DELETE FROM credentials")
        # Overwrite freed pages so the encrypted blobs do not linger in the file.
        with self._lock:
            try:
                self._conn.execute("PRAGMA secure_delete=ON")
                self._conn.execute("VACUUM")
            except sqlite3.OperationalError:
                pass

    # ------------------------------------------------------------------ audit + logs
    def audit(self, action: str, detail: Any = None, actor: str = "user") -> None:
        self.execute(
            "INSERT INTO audit_log(ts, actor, action, detail) VALUES (?,?,?,?)",
            (time.time(), actor, action, redact(_dumps(detail)) if detail is not None else None),
        )

    def log(self, level: str, source: str, message: str) -> None:
        self.execute(
            "INSERT INTO logs(ts, level, source, message) VALUES (?,?,?,?)",
            (time.time(), level.upper(), source, redact(message)),
        )

    def connection_event(self, event: str, detail: Any = None) -> None:
        self.execute(
            "INSERT INTO connection_events(ts, event, detail) VALUES (?,?,?)",
            (time.time(), event, redact(_dumps(detail)) if detail is not None else None),
        )

    def risk_event(self, event: str, severity: str, detail: Any = None) -> None:
        self.execute(
            "INSERT INTO risk_events(ts, event, severity, detail) VALUES (?,?,?,?)",
            (time.time(), event, severity, _dumps(detail) if detail is not None else None),
        )

    def record_signal(self, symbol: str, strategy: str | None, decision: str, side: str | None,
                      explanation: Any, mode: str) -> None:
        self.execute(
            "INSERT INTO signals(ts, symbol, strategy, decision, side, explanation, mode) VALUES (?,?,?,?,?,?,?)",
            (time.time(), symbol, strategy, decision, side, _dumps(explanation), mode),
        )

    # ------------------------------------------------------------------ orders
    def get_order(self, client_order_id: str) -> dict | None:
        rows = self.query("SELECT * FROM orders WHERE client_order_id=?", (client_order_id,))
        return rows[0] if rows else None

    def insert_order_intent(self, client_order_id: str, symbol: str, side: str, type_: str,
                            purpose: str, qty: float | None, price: float | None) -> bool:
        """Insert a PENDING order row. Returns False if the id already exists (duplicate)."""
        now = time.time()
        try:
            self.execute(
                "INSERT INTO orders(ts, client_order_id, symbol, side, type, purpose, qty, price, status, updated_at) "
                "VALUES (?,?,?,?,?,?,?,?, 'PENDING_SUBMIT', ?)",
                (now, client_order_id, symbol, side, type_, purpose, qty, price, now),
            )
            return True
        except sqlite3.IntegrityError:
            return False

    def update_order(self, client_order_id: str, **fields: Any) -> None:
        if not fields:
            return
        if "response" in fields and not isinstance(fields["response"], str):
            fields["response"] = _dumps(fields["response"])
        cols = ", ".join(f"{k}=?" for k in fields)
        self.execute(
            f"UPDATE orders SET {cols}, updated_at=? WHERE client_order_id=?",
            (*fields.values(), time.time(), client_order_id),
        )

    # ------------------------------------------------------------------ trades
    def open_trade(self, **fields: Any) -> int:
        fields.setdefault("status", "OPEN")
        if "explanation" in fields and not isinstance(fields["explanation"], str):
            fields["explanation"] = _dumps(fields["explanation"])
        cols = ", ".join(fields)
        marks = ", ".join("?" for _ in fields)
        cur = self.execute(f"INSERT INTO trades({cols}) VALUES ({marks})", fields.values())
        return int(cur.lastrowid)

    def close_trade(self, trade_id: int, **fields: Any) -> None:
        fields.setdefault("status", "CLOSED")
        cols = ", ".join(f"{k}=?" for k in fields)
        self.execute(f"UPDATE trades SET {cols} WHERE id=?", (*fields.values(), trade_id))

    def open_trades(self) -> list[dict]:
        return self.query("SELECT * FROM trades WHERE status='OPEN' ORDER BY entry_ts")

    def closed_trades(self, limit: int = 1000) -> list[dict]:
        return self.query("SELECT * FROM trades WHERE status='CLOSED' ORDER BY exit_ts DESC LIMIT ?", (limit,))

    # ------------------------------------------------------------------ candles
    def upsert_candles(self, symbol: str, interval: str, rows: list[dict], source: str) -> int:
        with self._lock:
            self._conn.execute("BEGIN")
            try:
                for r in rows:
                    self._conn.execute(
                        "INSERT OR REPLACE INTO candles VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        (symbol, interval, int(r["open_time"]), r["open"], r["high"], r["low"], r["close"],
                         r["volume"], int(r["close_time"]), r.get("quote_volume"), r.get("trades"),
                         r.get("taker_buy_volume"), source),
                    )
                self._conn.execute("COMMIT")
            except Exception:
                self._conn.execute("ROLLBACK")
                raise
        return len(rows)

    def load_candles(self, symbol: str, interval: str, start_ms: int | None = None,
                     end_ms: int | None = None) -> list[dict]:
        sql = "SELECT * FROM candles WHERE symbol=? AND interval=?"
        params: list[Any] = [symbol, interval]
        if start_ms is not None:
            sql += " AND open_time>=?"
            params.append(start_ms)
        if end_ms is not None:
            sql += " AND open_time<?"
            params.append(end_ms)
        return self.query(sql + " ORDER BY open_time", params)

    def datasets(self) -> list[dict]:
        return self.query(
            "SELECT symbol, interval, source, COUNT(*) AS bars, MIN(open_time) AS start, MAX(open_time) AS end "
            "FROM candles GROUP BY symbol, interval, source ORDER BY symbol, interval"
        )

    def upsert_funding(self, symbol: str, rows: list[tuple[int, float]]) -> None:
        with self._lock:
            for t, rate in rows:
                self._conn.execute("INSERT OR REPLACE INTO funding_rates VALUES (?,?,?)", (symbol, int(t), float(rate)))

    def load_funding(self, symbol: str) -> list[tuple[int, float]]:
        rows = self.query("SELECT funding_time, rate FROM funding_rates WHERE symbol=? ORDER BY funding_time", (symbol,))
        return [(r["funding_time"], r["rate"]) for r in rows]
