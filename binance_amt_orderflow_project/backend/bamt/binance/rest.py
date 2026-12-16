"""Binance USDⓈ-M Futures DEMO REST connector.

Only https://demo-fapi.binance.com is reachable through this class: the base URL is
validated by :func:`bamt.config.assert_demo_url` on construction and every request
URL is validated again before it is sent.

Endpoints used (USDⓈ-M Futures API, demo environment mirrors the production paths):

=====================  =========================================  ========
Purpose                Path                                       Security
=====================  =========================================  ========
Connectivity           GET  /fapi/v1/ping                         NONE
Server time            GET  /fapi/v1/time                         NONE
Exchange filters       GET  /fapi/v1/exchangeInfo                 NONE
Candles                GET  /fapi/v1/klines                       NONE
Aggregate trades       GET  /fapi/v1/aggTrades                    NONE
Order book snapshot    GET  /fapi/v1/depth                        NONE
Mark price / funding   GET  /fapi/v1/premiumIndex                 NONE
Funding history        GET  /fapi/v1/fundingRate                  NONE
Account                GET  /fapi/v3/account (fallback v2)        USER_DATA
Balances               GET  /fapi/v3/balance (fallback v2)        USER_DATA
Positions              GET  /fapi/v3/positionRisk (fallback v2)   USER_DATA
Position mode          GET  /fapi/v1/positionSide/dual            USER_DATA
Open orders            GET  /fapi/v1/openOrders                   USER_DATA
All orders             GET  /fapi/v1/allOrders                    USER_DATA
Query order            GET  /fapi/v1/order                        USER_DATA
User trades            GET  /fapi/v1/userTrades                   USER_DATA
New order              POST /fapi/v1/order                        TRADE
Cancel order           DELETE /fapi/v1/order                      TRADE
Cancel all             DELETE /fapi/v1/allOpenOrders              TRADE
Leverage               POST /fapi/v1/leverage                     TRADE
Conditional (algo)     POST /fapi/v1/algoOrder                    TRADE
Open algo orders       GET  /fapi/v1/openAlgoOrders               USER_DATA
Cancel algo order      DELETE /fapi/v1/algoOrder                  TRADE
Cancel all algo        DELETE /fapi/v1/algoOpenOrders             TRADE
User data stream       POST/PUT/DELETE /fapi/v1/listenKey         USER_STREAM
=====================  =========================================  ========

There is deliberately no method for transfers or withdrawals.
"""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import logging
import re
import time
from decimal import Decimal, ROUND_DOWN
from typing import Any
from urllib.parse import urlencode

import httpx

from ..config import DEMO_REST_BASE, assert_demo_url
from ..security.redaction import register_secret
from .errors import (
    BinanceAPIError,
    BinanceNetworkError,
    BinanceRateLimitError,
    BinanceUnknownExecutionStatus,
)

log = logging.getLogger("bamt.binance.rest")

CLIENT_ORDER_ID_RE = re.compile(r"^[\.A-Z\:/a-z0-9_-]{1,36}$")
API_KEY_RE = re.compile(r"^[A-Za-z0-9]{16,128}$")


def validate_credential_format(api_key: str, api_secret: str) -> None:
    if not API_KEY_RE.match(api_key or ""):
        raise ValueError("API key format is invalid (expected 16-128 alphanumeric characters).")
    if not API_KEY_RE.match(api_secret or ""):
        raise ValueError(
            "API secret format is invalid. HMAC (alphanumeric) demo keys are supported; "
            "Ed25519/RSA private keys are not supported by this build."
        )
    if api_key == api_secret:
        raise ValueError("API key and secret must differ.")


def round_step(value: float, step: float) -> float:
    """Round ``value`` DOWN to a multiple of ``step`` using decimal arithmetic."""
    if step <= 0:
        return value
    d_step = Decimal(str(step))
    return float((Decimal(str(value)) / d_step).to_integral_value(rounding=ROUND_DOWN) * d_step)


def round_price(value: float, tick: float) -> float:
    if tick <= 0:
        return value
    d_tick = Decimal(str(tick))
    return float((Decimal(str(value)) / d_tick).quantize(Decimal(1)) * d_tick)


class BinanceDemoClient:
    def __init__(
        self,
        api_key: str | None = None,
        api_secret: str | None = None,
        base_url: str = DEMO_REST_BASE,
        transport: httpx.AsyncBaseTransport | None = None,
        recv_window: int = 5000,
        timeout: float = 10.0,
        max_get_retries: int = 3,
    ):
        self.base_url = assert_demo_url(base_url.rstrip("/"))
        self._api_key = api_key
        self._api_secret = api_secret.encode() if api_secret else None
        register_secret(api_key)
        register_secret(api_secret)
        self.recv_window = recv_window
        self.max_get_retries = max_get_retries
        self.time_offset_ms = 0
        self._time_synced_at = 0.0
        self.consecutive_failures = 0
        self.last_success_ts: float | None = None
        self.used_weight: str | None = None
        self._http = httpx.AsyncClient(timeout=timeout, transport=transport, follow_redirects=False)
        self._exchange_info: dict | None = None
        self._exchange_info_ts = 0.0
        self._algo_supported: bool | None = None

    @property
    def has_credentials(self) -> bool:
        return bool(self._api_key and self._api_secret)

    async def aclose(self) -> None:
        await self._http.aclose()

    # ------------------------------------------------------------------ core
    def _sign(self, query: str) -> str:
        assert self._api_secret is not None
        return hmac.new(self._api_secret, query.encode(), hashlib.sha256).hexdigest()

    async def sync_time(self) -> int:
        local_before = int(time.time() * 1000)
        data = await self._request("GET", "/fapi/v1/time")
        local_after = int(time.time() * 1000)
        self.time_offset_ms = int(data["serverTime"]) - (local_before + local_after) // 2
        self._time_synced_at = time.time()
        return self.time_offset_ms

    def _timestamp(self) -> int:
        return int(time.time() * 1000) + self.time_offset_ms

    async def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        signed: bool = False,
        api_key_only: bool = False,
        _ts_retry: bool = True,
    ) -> Any:
        params = {k: v for k, v in (params or {}).items() if v is not None}
        headers: dict[str, str] = {}
        if signed or api_key_only:
            if not self.has_credentials:
                raise BinanceAPIError(401, None, "No demo API credentials configured.", path)
            headers["X-MBX-APIKEY"] = self._api_key  # type: ignore[assignment]
        if signed:
            if time.time() - self._time_synced_at > 1800:
                try:
                    await self.sync_time()
                except Exception:  # time sync failure is non-fatal; the call may still work
                    pass
            params["recvWindow"] = self.recv_window
            params["timestamp"] = self._timestamp()
            query = urlencode(params, doseq=True)
            query = f"{query}&signature={self._sign(query)}"
        else:
            query = urlencode(params, doseq=True)
        url = assert_demo_url(f"{self.base_url}{path}" + (f"?{query}" if query else ""))

        attempts = self.max_get_retries if method == "GET" else 1
        last_exc: Exception | None = None
        for attempt in range(attempts):
            try:
                resp = await self._http.request(method, url, headers=headers)
            except (httpx.TimeoutException, httpx.TransportError) as exc:
                last_exc = exc
                self.consecutive_failures += 1
                if attempt + 1 < attempts:
                    await asyncio.sleep(min(0.5 * 2**attempt, 4))
                    continue
                raise BinanceNetworkError(f"{method} {path} failed: {type(exc).__name__}") from exc
            self.used_weight = resp.headers.get("x-mbx-used-weight-1m", self.used_weight)
            if resp.status_code >= 500 and method == "GET" and attempt + 1 < attempts:
                await asyncio.sleep(min(0.5 * 2**attempt, 4))
                continue
            return await self._handle_response(resp, method, path, params, signed, api_key_only, _ts_retry)
        raise BinanceNetworkError(f"{method} {path} failed") from last_exc  # pragma: no cover

    async def _handle_response(self, resp: httpx.Response, method, path, params, signed, api_key_only, ts_retry):
        try:
            payload = resp.json()
        except ValueError:
            payload = None
        if resp.status_code == 200:
            self.consecutive_failures = 0
            self.last_success_ts = time.time()
            return payload
        self.consecutive_failures += 1
        code = payload.get("code") if isinstance(payload, dict) else None
        msg = payload.get("msg") if isinstance(payload, dict) else (resp.text[:200] or resp.reason_phrase)
        if resp.status_code in (418, 429):
            retry_after = resp.headers.get("Retry-After")
            raise BinanceRateLimitError(resp.status_code, code, msg, path, float(retry_after) if retry_after else None)
        err = BinanceAPIError(resp.status_code, code, msg, path)
        if err.is_timestamp_error and signed and ts_retry:
            await self.sync_time()
            params = {k: v for k, v in params.items() if k not in ("timestamp", "recvWindow", "signature")}
            return await self._request(method, path, params, signed, api_key_only, _ts_retry=False)
        raise err

    async def _request_with_fallback(self, method: str, paths: list[str], params=None, signed=True):
        last: BinanceAPIError | None = None
        for p in paths:
            try:
                return await self._request(method, p, params, signed=signed)
            except BinanceAPIError as exc:
                if exc.is_endpoint_missing:
                    last = exc
                    continue
                raise
        assert last is not None
        raise last

    # ------------------------------------------------------------------ public market data
    async def ping(self) -> bool:
        await self._request("GET", "/fapi/v1/ping")
        return True

    async def exchange_info(self, force: bool = False) -> dict:
        if force or self._exchange_info is None or time.time() - self._exchange_info_ts > 3600:
            self._exchange_info = await self._request("GET", "/fapi/v1/exchangeInfo")
            self._exchange_info_ts = time.time()
        return self._exchange_info

    async def symbol_filters(self, symbol: str) -> dict:
        info = await self.exchange_info()
        for s in info.get("symbols", []):
            if s.get("symbol") == symbol:
                return parse_symbol_filters(s)
        raise ValueError(f"Symbol {symbol} not found in demo exchangeInfo.")

    async def klines(self, symbol: str, interval: str, limit: int = 500, start_time: int | None = None,
                     end_time: int | None = None) -> list[dict]:
        raw = await self._request("GET", "/fapi/v1/klines", {
            "symbol": symbol, "interval": interval, "limit": limit, "startTime": start_time, "endTime": end_time})
        return [parse_kline(k) for k in raw]

    async def agg_trades(self, symbol: str, limit: int = 1000, start_time: int | None = None,
                         end_time: int | None = None, from_id: int | None = None) -> list[dict]:
        return await self._request("GET", "/fapi/v1/aggTrades", {
            "symbol": symbol, "limit": limit, "startTime": start_time, "endTime": end_time, "fromId": from_id})

    async def depth(self, symbol: str, limit: int = 1000) -> dict:
        return await self._request("GET", "/fapi/v1/depth", {"symbol": symbol, "limit": limit})

    async def premium_index(self, symbol: str) -> dict:
        return await self._request("GET", "/fapi/v1/premiumIndex", {"symbol": symbol})

    async def funding_rate_history(self, symbol: str, start_time: int | None = None, end_time: int | None = None,
                                   limit: int = 1000) -> list[dict]:
        return await self._request("GET", "/fapi/v1/fundingRate", {
            "symbol": symbol, "startTime": start_time, "endTime": end_time, "limit": limit})

    # ------------------------------------------------------------------ account
    async def account(self) -> dict:
        return await self._request_with_fallback("GET", ["/fapi/v3/account", "/fapi/v2/account"])

    async def balances(self) -> list[dict]:
        return await self._request_with_fallback("GET", ["/fapi/v3/balance", "/fapi/v2/balance"])

    async def position_risk(self, symbol: str | None = None) -> list[dict]:
        return await self._request_with_fallback(
            "GET", ["/fapi/v3/positionRisk", "/fapi/v2/positionRisk"], {"symbol": symbol})

    async def position_mode(self) -> dict:
        return await self._request("GET", "/fapi/v1/positionSide/dual", signed=True)

    async def open_orders(self, symbol: str | None = None) -> list[dict]:
        return await self._request("GET", "/fapi/v1/openOrders", {"symbol": symbol}, signed=True)

    async def all_orders(self, symbol: str, limit: int = 100, start_time: int | None = None) -> list[dict]:
        return await self._request("GET", "/fapi/v1/allOrders",
                                   {"symbol": symbol, "limit": limit, "startTime": start_time}, signed=True)

    async def query_order(self, symbol: str, client_order_id: str) -> dict:
        return await self._request("GET", "/fapi/v1/order",
                                   {"symbol": symbol, "origClientOrderId": client_order_id}, signed=True)

    async def user_trades(self, symbol: str, start_time: int | None = None, limit: int = 500) -> list[dict]:
        return await self._request("GET", "/fapi/v1/userTrades",
                                   {"symbol": symbol, "startTime": start_time, "limit": limit}, signed=True)

    async def change_leverage(self, symbol: str, leverage: int) -> dict:
        return await self._request("POST", "/fapi/v1/leverage", {"symbol": symbol, "leverage": int(leverage)},
                                   signed=True)

    # ------------------------------------------------------------------ orders
    async def new_order(self, *, symbol: str, side: str, type: str, client_order_id: str,
                        quantity: float | None = None, price: float | None = None,
                        reduce_only: bool | None = None, time_in_force: str | None = None,
                        stop_price: float | None = None, close_position: bool | None = None,
                        working_type: str | None = None) -> dict:
        """Submit an order idempotently.

        If the transport fails (timeout, connection reset) the outcome is unknown, so the
        order is looked up by its ``newClientOrderId``. Only if Binance confirms the order
        does not exist is it reported as not placed. It is never blindly re-sent.
        """
        if not CLIENT_ORDER_ID_RE.match(client_order_id):
            raise ValueError("client_order_id must match ^[.A-Z:/a-z0-9_-]{1,36}$")
        params = {
            "symbol": symbol, "side": side, "type": type, "newClientOrderId": client_order_id,
            "quantity": _fmt(quantity), "price": _fmt(price), "timeInForce": time_in_force,
            "reduceOnly": _bool(reduce_only), "stopPrice": _fmt(stop_price),
            "closePosition": _bool(close_position), "workingType": working_type, "newOrderRespType": "RESULT",
        }
        try:
            return await self._request("POST", "/fapi/v1/order", params, signed=True)
        except BinanceNetworkError:
            return await self.reconcile_order(symbol, client_order_id)
        except BinanceAPIError as exc:
            if exc.status >= 500:
                return await self.reconcile_order(symbol, client_order_id)
            raise

    async def reconcile_order(self, symbol: str, client_order_id: str, attempts: int = 3) -> dict:
        for attempt in range(attempts):
            try:
                order = await self.query_order(symbol, client_order_id)
                order["_reconciled"] = True
                return order
            except BinanceAPIError as exc:
                if exc.is_unknown_order:
                    return {"status": "NOT_FOUND", "clientOrderId": client_order_id, "_reconciled": True}
                last = exc
            except BinanceNetworkError as exc:
                last = exc
            await asyncio.sleep(min(1.0 * 2**attempt, 5))
        raise BinanceUnknownExecutionStatus(
            f"Could not confirm whether order {client_order_id} was placed: {last}")

    async def cancel_order(self, symbol: str, client_order_id: str) -> dict:
        return await self._request("DELETE", "/fapi/v1/order",
                                   {"symbol": symbol, "origClientOrderId": client_order_id}, signed=True)

    async def cancel_all_open_orders(self, symbol: str) -> dict:
        return await self._request("DELETE", "/fapi/v1/allOpenOrders", {"symbol": symbol}, signed=True)

    # ------------------------------------------------------------------ protective (conditional) orders
    async def place_protective_order(self, *, symbol: str, side: str, kind: str, trigger_price: float,
                                     client_id: str, working_type: str = "MARK_PRICE") -> dict:
        """Place an exchange-side STOP_MARKET / TAKE_PROFIT_MARKET that closes the whole position.

        Binance migrated USDⓈ-M conditional orders to the Algo Order service
        (``POST /fapi/v1/algoOrder`` with ``algoType=CONDITIONAL``); the classic order
        endpoint rejects them with ``-4120``. This method tries the Algo endpoint first and
        falls back to the classic endpoint only if the Algo endpoint is absent on the demo host.
        """
        if kind not in ("STOP_MARKET", "TAKE_PROFIT_MARKET"):
            raise ValueError("kind must be STOP_MARKET or TAKE_PROFIT_MARKET")
        if self._algo_supported is not False:
            try:
                resp = await self._request("POST", "/fapi/v1/algoOrder", {
                    "algoType": "CONDITIONAL", "symbol": symbol, "side": side, "type": kind,
                    "triggerPrice": _fmt(trigger_price), "closePosition": "true", "workingType": working_type,
                    "priceProtect": "true", "clientAlgoId": client_id,
                }, signed=True)
                self._algo_supported = True
                resp["_via"] = "algo"
                return resp
            except BinanceAPIError as exc:
                if not exc.is_endpoint_missing:
                    raise
                self._algo_supported = False
        resp = await self.new_order(symbol=symbol, side=side, type=kind, client_order_id=client_id,
                                    stop_price=trigger_price, close_position=True, working_type=working_type)
        resp["_via"] = "classic"
        return resp

    async def open_algo_orders(self, symbol: str | None = None) -> list[dict]:
        if self._algo_supported is False:
            return []
        try:
            data = await self._request("GET", "/fapi/v1/openAlgoOrders", {"symbol": symbol}, signed=True)
        except BinanceAPIError as exc:
            if exc.is_endpoint_missing:
                self._algo_supported = False
                return []
            raise
        if isinstance(data, dict):
            return data.get("orders", data.get("rows", []))
        return data or []

    async def cancel_all_protective(self, symbol: str) -> None:
        if self._algo_supported is not False:
            try:
                await self._request("DELETE", "/fapi/v1/algoOpenOrders", {"symbol": symbol}, signed=True)
            except BinanceAPIError as exc:
                if not exc.is_endpoint_missing:
                    raise
                self._algo_supported = False
        await self.cancel_all_open_orders(symbol)

    # ------------------------------------------------------------------ user data stream
    async def new_listen_key(self) -> str:
        data = await self._request("POST", "/fapi/v1/listenKey", api_key_only=True)
        register_secret(data["listenKey"])
        return data["listenKey"]

    async def keepalive_listen_key(self) -> None:
        await self._request("PUT", "/fapi/v1/listenKey", api_key_only=True)

    async def close_listen_key(self) -> None:
        await self._request("DELETE", "/fapi/v1/listenKey", api_key_only=True)


# ---------------------------------------------------------------------- parsing helpers
def _fmt(value: float | None) -> str | None:
    if value is None:
        return None
    return format(Decimal(str(value)).normalize(), "f")


def _bool(value: bool | None) -> str | None:
    if value is None:
        return None
    return "true" if value else "false"


def parse_kline(k: list) -> dict:
    return {
        "open_time": int(k[0]), "open": float(k[1]), "high": float(k[2]), "low": float(k[3]),
        "close": float(k[4]), "volume": float(k[5]), "close_time": int(k[6]), "quote_volume": float(k[7]),
        "trades": int(k[8]), "taker_buy_volume": float(k[9]),
    }


def parse_symbol_filters(s: dict) -> dict:
    out = {"symbol": s["symbol"], "tick_size": 0.0, "step_size": 0.0, "min_qty": 0.0, "max_qty": float("inf"),
           "market_step_size": 0.0, "market_min_qty": 0.0, "market_max_qty": float("inf"), "min_notional": 0.0,
           "price_precision": s.get("pricePrecision"), "quantity_precision": s.get("quantityPrecision"),
           "status": s.get("status"), "contract_type": s.get("contractType")}
    for f in s.get("filters", []):
        t = f.get("filterType")
        if t == "PRICE_FILTER":
            out["tick_size"] = float(f["tickSize"])
        elif t == "LOT_SIZE":
            out["step_size"] = float(f["stepSize"])
            out["min_qty"] = float(f["minQty"])
            out["max_qty"] = float(f["maxQty"])
        elif t == "MARKET_LOT_SIZE":
            out["market_step_size"] = float(f["stepSize"])
            out["market_min_qty"] = float(f["minQty"])
            out["market_max_qty"] = float(f["maxQty"])
        elif t == "MIN_NOTIONAL":
            out["min_notional"] = float(f.get("notional", f.get("minNotional", 0)))
    if not out["market_step_size"]:
        out["market_step_size"] = out["step_size"]
        out["market_min_qty"] = out["min_qty"]
        out["market_max_qty"] = out["max_qty"]
    return out
