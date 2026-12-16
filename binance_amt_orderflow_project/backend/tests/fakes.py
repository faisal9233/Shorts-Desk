"""In-process fake of the Binance USDⓈ-M demo REST API for tests.

It verifies HMAC signatures exactly like Binance (HMAC-SHA256 of the query string
without the signature), simulates market fills at a configurable mark price, one-way
positions, conditional (algo) orders and user trades, and can inject failures.
TEST FIXTURE ONLY — never used by the application.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl, urlsplit

import httpx

DEMO_KEY = "A" * 32 + "demoKey0000000000000000000000001"
DEMO_SECRET = "S" * 32 + "demoSecret000000000000000000001"


def make_klines(n: int, start_ms: int, interval_ms: int, base: float = 30000.0, seed: int = 1) -> list[list]:
    import numpy as np

    rng = np.random.default_rng(seed)
    p = base * np.exp(np.cumsum(rng.normal(0, 0.002, n)))
    out = []
    for i in range(n):
        o = p[i - 1] if i else p[0]
        c = p[i]
        h = max(o, c) * (1 + abs(rng.normal(0, 0.001)))
        l = min(o, c) * (1 - abs(rng.normal(0, 0.001)))
        v = float(abs(rng.normal(100, 30)) + 1)
        ot = start_ms + i * interval_ms
        out.append([ot, f"{o:.2f}", f"{h:.2f}", f"{l:.2f}", f"{c:.2f}", f"{v:.3f}", ot + interval_ms - 1,
                    f"{v * c:.2f}", 100, f"{v * rng.uniform(0.3, 0.7):.3f}", "0", "0"])
    return out


class FakeExchange:
    def __init__(self):
        self.keys = {DEMO_KEY: DEMO_SECRET}
        self.mark = {"BTCUSDT": 30000.0}
        self.positions: dict[str, dict] = {}
        self.orders: dict[str, dict] = {}
        self.algo: dict[str, dict] = {}
        self.fills: list[dict] = []
        self.leverage: dict[str, int] = {}
        self.wallet = 10_000.0
        self.dual_side = False
        self.algo_supported = True
        self.fail_queue: list[tuple[str, str, object]] = []  # (method, path, action)
        self.requests: list[tuple[str, str, dict]] = []
        self.time_skew_ms = 0
        self.agg_trades_enabled = True
        self.order_seq = 1000
        self.klines_override: list[list] | None = None
        self.partial_fill_ratio: float | None = None

    # ------------------------------------------------------------------ helpers
    def fail_next(self, method: str, path: str, action) -> None:
        """action: 'network' | 'network_after_apply' | (status, code, msg)"""
        self.fail_queue.append((method, path, action))

    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(self.handle)

    def _err(self, status, code, msg):
        return httpx.Response(status, json={"code": code, "msg": msg})

    def _pos(self, sym):
        return self.positions.setdefault(sym, {"amt": 0.0, "entry": 0.0})

    def _fill(self, sym, side, qty, price, reduce_only=False, cid=None):
        pos = self._pos(sym)
        signed = qty if side == "BUY" else -qty
        realized = 0.0
        if reduce_only:
            if pos["amt"] == 0 or (pos["amt"] > 0) == (signed > 0):
                return 0.0
            qty = min(qty, abs(pos["amt"]))
            signed = qty if side == "BUY" else -qty
        if pos["amt"] != 0 and (pos["amt"] > 0) != (signed > 0):
            closing = min(abs(signed), abs(pos["amt"]))
            realized = (price - pos["entry"]) * closing * (1 if pos["amt"] > 0 else -1)
            pos["amt"] += signed
            if abs(pos["amt"]) < 1e-12:
                pos["amt"], pos["entry"] = 0.0, 0.0
        else:
            new = pos["amt"] + signed
            pos["entry"] = (pos["entry"] * abs(pos["amt"]) + price * abs(signed)) / abs(new)
            pos["amt"] = new
        fee = price * qty * 0.0005
        self.wallet += realized - fee
        self.fills.append({"symbol": sym, "side": side, "qty": str(qty), "price": str(price),
                           "realizedPnl": str(realized), "commission": str(fee), "commissionAsset": "USDT",
                           "time": int(time.time() * 1000), "orderId": self.order_seq, "clientOrderId": cid})
        return qty

    def trigger(self, sym: str, price: float) -> list[str]:
        """Move the mark price and fire any conditional orders it crosses."""
        self.mark[sym] = price
        fired = []
        for aid, o in list(self.algo.items()):
            if o["symbol"] != sym or o["status"] != "NEW":
                continue
            trig = float(o["triggerPrice"])
            hit = (o["type"] == "STOP_MARKET" and ((o["side"] == "SELL" and price <= trig) or (o["side"] == "BUY" and price >= trig))) or \
                  (o["type"] == "TAKE_PROFIT_MARKET" and ((o["side"] == "SELL" and price >= trig) or (o["side"] == "BUY" and price <= trig)))
            if hit:
                pos = self._pos(sym)
                if pos["amt"] != 0:
                    self._fill(sym, o["side"], abs(pos["amt"]), price, reduce_only=True, cid=aid)
                o["status"] = "FINISHED"
                fired.append(aid)
        return fired

    # ------------------------------------------------------------------ dispatcher
    def handle(self, request: httpx.Request) -> httpx.Response:
        url = urlsplit(str(request.url))
        assert url.hostname == "demo-fapi.binance.com", f"fake exchange got non-demo host {url.hostname}"
        method, path = request.method, url.path
        raw_query = url.query
        params = dict(parse_qsl(raw_query, keep_blank_values=True))
        self.requests.append((method, path, params))
        for idx, (m, p, action) in enumerate(self.fail_queue):
            if m == method and p == path:
                self.fail_queue.pop(idx)
                if action == "network":
                    raise httpx.ConnectError("simulated network failure", request=request)
                if action == "network_after_apply":
                    self._route(method, path, params, request, raw_query)
                    raise httpx.ReadTimeout("simulated lost response", request=request)
                status, code, msg = action
                return self._err(status, code, msg)
        return self._route(method, path, params, request, raw_query)

    def _auth(self, request, params, raw_query, signed=True):
        key = request.headers.get("X-MBX-APIKEY")
        if key not in self.keys:
            return self._err(401, -2015, "Invalid API-key, IP, or permissions for action.")
        if not signed:
            return None
        if "signature" not in params:
            return self._err(400, -1102, "Mandatory parameter 'signature' was not sent.")
        payload = raw_query.rsplit("&signature=", 1)[0]
        expected = hmac.new(self.keys[key].encode(), payload.encode(), hashlib.sha256).hexdigest()
        if expected != params["signature"]:
            return self._err(400, -1022, "Signature for this request is not valid.")
        server = int(time.time() * 1000) + self.time_skew_ms
        if abs(int(params["timestamp"]) - server) > int(params.get("recvWindow", 5000)):
            return self._err(400, -1021, "Timestamp for this request is outside of the recvWindow.")
        return None

    def _route(self, method, path, params, request, raw_query):
        ok = lambda data: httpx.Response(200, json=data)  # noqa: E731
        public = {"/fapi/v1/ping", "/fapi/v1/time", "/fapi/v1/exchangeInfo", "/fapi/v1/klines", "/fapi/v1/depth",
                  "/fapi/v1/aggTrades", "/fapi/v1/premiumIndex", "/fapi/v1/fundingRate"}
        if path in public:
            if path == "/fapi/v1/ping":
                return ok({})
            if path == "/fapi/v1/time":
                return ok({"serverTime": int(time.time() * 1000) + self.time_skew_ms})
            if path == "/fapi/v1/exchangeInfo":
                return ok({"symbols": [{"symbol": "BTCUSDT", "status": "TRADING", "contractType": "PERPETUAL",
                                        "pricePrecision": 2, "quantityPrecision": 3, "filters": [
                                            {"filterType": "PRICE_FILTER", "tickSize": "0.10"},
                                            {"filterType": "LOT_SIZE", "stepSize": "0.001", "minQty": "0.001", "maxQty": "1000"},
                                            {"filterType": "MARKET_LOT_SIZE", "stepSize": "0.001", "minQty": "0.001", "maxQty": "120"},
                                            {"filterType": "MIN_NOTIONAL", "notional": "100"}]}]})
            if path == "/fapi/v1/klines":
                limit = int(params.get("limit", 500))
                if self.klines_override is not None:
                    return ok(self.klines_override[-limit:])
                now = int(time.time() * 1000) // 300000 * 300000
                return ok(make_klines(limit, now - limit * 300000, 300000))
            if path == "/fapi/v1/depth":
                m = self.mark["BTCUSDT"]
                return ok({"lastUpdateId": 100, "bids": [[f"{m - i:.1f}", "1.0"] for i in range(1, 30)],
                           "asks": [[f"{m + i:.1f}", "1.0"] for i in range(1, 30)]})
            if path == "/fapi/v1/premiumIndex":
                return ok({"symbol": params.get("symbol"), "markPrice": str(self.mark.get(params.get("symbol"), 0)),
                           "lastFundingRate": "0.0001"})
            if path == "/fapi/v1/fundingRate":
                return ok([])
            if path == "/fapi/v1/aggTrades":
                if not self.agg_trades_enabled or params.get("endTime"):
                    return ok([])  # one page of deterministic trades; pagination ends here
                m, now = self.mark["BTCUSDT"], int(time.time() * 1000)
                n = min(int(params.get("limit", 500)), 600)
                return ok([{"a": i, "p": f"{m + ((i * 7) % 11 - 5) * 0.5:.1f}", "q": f"{0.001 * (1 + i % 9):.3f}",
                            "f": i, "l": i, "T": now - (n - i) * 1000, "m": i % 3 == 0} for i in range(n)])
            return ok([])
        if path.startswith("/fapi/v1/listenKey"):
            err = self._auth(request, params, raw_query, signed=False)
            return err or ok({"listenKey": "L" * 60})
        err = self._auth(request, params, raw_query)
        if err:
            return err
        sym = params.get("symbol")
        if path in ("/fapi/v3/account", "/fapi/v2/account"):
            upnl = sum((self.mark.get(s, 0) - p["entry"]) * p["amt"] for s, p in self.positions.items())
            return ok({"totalWalletBalance": str(self.wallet), "totalMarginBalance": str(self.wallet + upnl),
                       "availableBalance": str(self.wallet), "totalUnrealizedProfit": str(upnl),
                       "assets": [{"asset": "USDT", "walletBalance": str(self.wallet), "availableBalance": str(self.wallet)}],
                       "positions": [{"symbol": s, "positionAmt": str(p["amt"])} for s, p in self.positions.items()]})
        if path in ("/fapi/v3/balance", "/fapi/v2/balance"):
            return ok([{"asset": "USDT", "balance": str(self.wallet), "availableBalance": str(self.wallet)}])
        if path == "/fapi/v1/positionSide/dual":
            return ok({"dualSidePosition": self.dual_side})
        if path in ("/fapi/v3/positionRisk", "/fapi/v2/positionRisk"):
            rows = [{"symbol": s, "positionAmt": str(p["amt"]), "entryPrice": str(p["entry"]),
                     "markPrice": str(self.mark.get(s, 0)), "unRealizedProfit": str((self.mark.get(s, 0) - p["entry"]) * p["amt"]),
                     "liquidationPrice": "0"} for s, p in self.positions.items() if sym in (None, s)]
            return ok(rows)
        if path == "/fapi/v1/leverage":
            self.leverage[sym] = int(params["leverage"])
            return ok({"symbol": sym, "leverage": int(params["leverage"])})
        if path == "/fapi/v1/order":
            if method == "POST":
                cid = params["newClientOrderId"]
                if cid in self.orders:
                    return self._err(400, -4116, "ClientOrderId is duplicated.")
                if params["type"] in ("STOP_MARKET", "TAKE_PROFIT_MARKET") and self.algo_supported:
                    return self._err(400, -4120, "Order type not supported for this endpoint. Please use the Algo Order API endpoints instead.")
                self.order_seq += 1
                order = {"orderId": self.order_seq, "clientOrderId": cid, "symbol": sym, "side": params["side"],
                         "type": params["type"], "origQty": params.get("quantity"), "status": "NEW", "executedQty": "0",
                         "avgPrice": "0", "reduceOnly": params.get("reduceOnly") == "true"}
                if params["type"] == "MARKET":
                    qty = float(params["quantity"])
                    if self.partial_fill_ratio:
                        qty = round(qty * self.partial_fill_ratio, 3)
                    done = self._fill(sym, params["side"], qty, self.mark[sym], params.get("reduceOnly") == "true", cid)
                    order.update(status="FILLED" if not self.partial_fill_ratio else "EXPIRED",
                                 executedQty=str(done), avgPrice=str(self.mark[sym]))
                else:
                    order["stopPrice"] = params.get("stopPrice")
                self.orders[cid] = order
                return ok(order)
            if method == "GET":
                cid = params.get("origClientOrderId")
                if cid not in self.orders:
                    return self._err(400, -2013, "Order does not exist.")
                return ok(self.orders[cid])
            if method == "DELETE":
                cid = params.get("origClientOrderId")
                if cid not in self.orders:
                    return self._err(400, -2011, "Unknown order sent.")
                self.orders[cid]["status"] = "CANCELED"
                return ok(self.orders[cid])
        if path == "/fapi/v1/openOrders":
            return ok([o for o in self.orders.values() if o["status"] == "NEW" and sym in (None, o["symbol"])])
        if path == "/fapi/v1/allOrders":
            return ok([o for o in self.orders.values() if o["symbol"] == sym])
        if path == "/fapi/v1/allOpenOrders":
            for o in self.orders.values():
                if o["symbol"] == sym and o["status"] == "NEW":
                    o["status"] = "CANCELED"
            return ok({"code": 200, "msg": "The operation of cancel all open order is done."})
        if path == "/fapi/v1/userTrades":
            return ok([f for f in self.fills if f["symbol"] == sym])
        if path.startswith("/fapi/v1/algo") or path == "/fapi/v1/openAlgoOrders":
            if not self.algo_supported:
                return httpx.Response(404, text="Not Found")
            if path == "/fapi/v1/algoOrder" and method == "POST":
                cid = params["clientAlgoId"]
                if cid in self.algo:
                    return self._err(400, -4116, "ClientAlgoId is duplicated.")
                self.order_seq += 1
                self.algo[cid] = {"algoId": self.order_seq, "clientAlgoId": cid, "symbol": sym, "side": params["side"],
                                  "type": params["type"], "orderType": params["type"], "triggerPrice": params["triggerPrice"],
                                  "status": "NEW", "closePosition": params.get("closePosition")}
                return ok(self.algo[cid])
            if path == "/fapi/v1/openAlgoOrders":
                return ok([o for o in self.algo.values() if o["status"] == "NEW" and sym in (None, o["symbol"])])
            if path == "/fapi/v1/algoOpenOrders" and method == "DELETE":
                for o in self.algo.values():
                    if o["symbol"] == sym and o["status"] == "NEW":
                        o["status"] = "CANCELED"
                return ok({"code": 200, "msg": "success"})
        return httpx.Response(404, text=json.dumps({"code": -1, "msg": f"fake: no route {method} {path}"}))
