"""Credential storage and Binance demo connection management.

* The browser posts key + secret once, over the local API. They are validated, verified
  against the DEMO host, encrypted (AES-256-GCM) and stored. The secret is never
  returned, logged or sent anywhere except as an HMAC key for demo requests.
* "Production credential rejection": keys that do not authenticate on
  demo-fapi.binance.com are refused. Binance demo keys are issued separately from live
  keys, so a live key fails authentication on the demo host and is never stored.
* Withdrawal permission: the USDⓈ-M demo API does not expose API-key permission
  details (that is a Spot ``/sapi`` endpoint on the production host, which this app
  must not call). This application contains no transfer/withdrawal code, and the UI
  tells users to create demo keys with trading permission only.
"""

from __future__ import annotations

import logging
import time

import httpx

from ..config import Settings
from ..db import Database
from ..binance.errors import BinanceAPIError, BinanceError
from ..binance.rest import BinanceDemoClient, validate_credential_format
from ..security.crypto import CredentialCipher, CredentialDecryptError, mask_key
from ..security.redaction import forget_secret

log = logging.getLogger("bamt.connection")

AAD_KEY = "bamt:binance-demo:api_key:v1"
AAD_SECRET = "bamt:binance-demo:api_secret:v1"


class ConnectionManager:
    def __init__(self, settings: Settings, db: Database, cipher: CredentialCipher,
                 transport: httpx.AsyncBaseTransport | None = None):
        self.settings = settings
        self.db = db
        self.cipher = cipher
        self.transport = transport
        self.client: BinanceDemoClient | None = None
        self.public = BinanceDemoClient(base_url=settings.rest_base, transport=transport,
                                        recv_window=settings.recv_window_ms)
        self.last_verified: dict | None = None
        self.last_error: str | None = None

    def _make_client(self, key: str, secret: str) -> BinanceDemoClient:
        return BinanceDemoClient(key, secret, base_url=self.settings.rest_base, transport=self.transport,
                                 recv_window=self.settings.recv_window_ms)

    async def load_saved(self) -> bool:
        row = self.db.load_credentials()
        if not row:
            return False
        try:
            key = self.cipher.decrypt(row["api_key_enc"], AAD_KEY)
            secret = self.cipher.decrypt(row["api_secret_enc"], AAD_SECRET)
        except CredentialDecryptError as exc:
            self.last_error = str(exc)
            self.db.connection_event("decrypt_failed", str(exc))
            return False
        self.client = self._make_client(key, secret)
        del key, secret
        return True

    async def save_and_verify(self, api_key: str, api_secret: str) -> dict:
        api_key, api_secret = (api_key or "").strip(), (api_secret or "").strip()
        validate_credential_format(api_key, api_secret)
        candidate = self._make_client(api_key, api_secret)
        try:
            summary = await self._verify(candidate)
        except BinanceAPIError as exc:
            await candidate.aclose()
            forget_secret(api_secret)
            self.db.connection_event("verify_failed", {"code": exc.code, "status": exc.status})
            if exc.is_auth_error:
                raise PermissionError(
                    "Binance DEMO rejected these credentials (code %s). Only keys created for Binance "
                    "Demo Trading are accepted; live/production keys are refused." % exc.code) from exc
            raise
        except BinanceError:
            await candidate.aclose()
            forget_secret(api_secret)
            raise
        self.db.save_credentials(mask_key(api_key), self.cipher.encrypt(api_key, AAD_KEY),
                                 self.cipher.encrypt(api_secret, AAD_SECRET))
        self.db.mark_credentials_verified()
        if self.client:
            await self.client.aclose()
        self.client = candidate
        self.db.audit("credentials_saved", {"api_key": mask_key(api_key)})
        self.db.connection_event("connected", {"api_key": mask_key(api_key)})
        return self.status() | {"account": summary}

    async def _verify(self, client: BinanceDemoClient) -> dict:
        await client.ping()
        await client.sync_time()
        acct = await client.account()
        mode = await client.position_mode()
        summary = account_summary(acct)
        summary["dual_side_position"] = bool(mode.get("dualSidePosition"))
        summary["time_offset_ms"] = client.time_offset_ms
        self.last_verified = {"ts": time.time(), **summary}
        self.last_error = None
        return summary

    async def verify(self) -> dict:
        if not self.client:
            raise PermissionError("No demo credentials saved.")
        try:
            summary = await self._verify(self.client)
            self.db.mark_credentials_verified()
            self.db.connection_event("verified", None)
            return summary
        except BinanceError as exc:
            self.last_error = str(exc)
            self.db.connection_event("verify_failed", str(exc))
            raise

    async def disconnect(self, delete: bool = True) -> None:
        if self.client:
            await self.client.aclose()
        self.client = None
        self.last_verified = None
        if delete:
            self.db.delete_credentials()
            self.db.audit("credentials_deleted", None)
        self.db.connection_event("disconnected", {"deleted": delete})

    def status(self) -> dict:
        row = self.db.load_credentials()
        return {
            "environment": "DEMO",
            "rest_base": self.settings.rest_base,
            "ws_base": self.settings.ws_base,
            "credentials_saved": bool(row),
            "api_key_masked": row["api_key_masked"] if row else None,
            "verified_at": row["verified_at"] if row else None,
            "connected": self.client is not None and self.last_verified is not None,
            "last_verified": self.last_verified,
            "last_error": self.last_error,
            "consecutive_api_failures": self.client.consecutive_failures if self.client else 0,
            "time_offset_ms": self.client.time_offset_ms if self.client else None,
            "used_weight_1m": self.client.used_weight if self.client else None,
        }


def account_summary(acct: dict) -> dict:
    assets = {a.get("asset"): a for a in acct.get("assets", [])}
    usdt = assets.get("USDT", {})
    positions = [p for p in acct.get("positions", []) if float(p.get("positionAmt", 0) or 0) != 0]

    def f(k, src=acct):
        v = src.get(k)
        return float(v) if v not in (None, "") else None

    return {
        "total_wallet_balance": f("totalWalletBalance"),
        "total_margin_balance": f("totalMarginBalance"),
        "available_balance": f("availableBalance"),
        "total_unrealized_pnl": f("totalUnrealizedProfit"),
        "total_initial_margin": f("totalInitialMargin"),
        "total_maint_margin": f("totalMaintMargin"),
        "max_withdraw_amount": f("maxWithdrawAmount"),
        "usdt_wallet_balance": f("walletBalance", usdt) if usdt else None,
        "usdt_available": f("availableBalance", usdt) if usdt else None,
        "can_trade": acct.get("canTrade", True),
        "open_position_count": len(positions),
    }
