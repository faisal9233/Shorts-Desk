import asyncio
import inspect

import httpx
import pytest

from bamt.binance.errors import BinanceAPIError, BinanceNetworkError, BinanceRateLimitError
from bamt.binance.rest import BinanceDemoClient, parse_symbol_filters, round_price, round_step, validate_credential_format
from bamt.binance.ws import StreamClient
from bamt.config import DemoOnlyViolation
from tests.fakes import DEMO_KEY, DEMO_SECRET


def client(fake, key=DEMO_KEY, secret=DEMO_SECRET):
    return BinanceDemoClient(key, secret, transport=fake.transport())


async def test_signed_request_accepted_by_signature_check(fake):
    c = client(fake)
    acct = await c.account()
    assert float(acct["totalWalletBalance"]) == 10_000
    method, path, params = fake.requests[-1]
    assert path == "/fapi/v3/account" and "signature" in params and "timestamp" in params


async def test_bad_secret_is_auth_error(fake):
    c = client(fake, secret="X" * 64)
    with pytest.raises(BinanceAPIError) as ei:
        await c.account()
    assert ei.value.code == -1022 and ei.value.is_auth_error


async def test_unknown_key_rejected(fake):
    c = client(fake, key="B" * 64)
    with pytest.raises(BinanceAPIError) as ei:
        await c.account()
    assert ei.value.code == -2015 and ei.value.is_auth_error


async def test_timestamp_error_triggers_resync_and_retry(fake):
    c = client(fake)
    await c.sync_time()
    fake.time_skew_ms = 60_000  # server clock moved: our timestamp is now outside recvWindow
    acct = await c.account()
    assert acct and abs(c.time_offset_ms - 60_000) < 2_000


async def test_rate_limit_error(fake):
    fake.fail_next("GET", "/fapi/v1/openOrders", (429, -1003, "Too many requests"))
    with pytest.raises(BinanceRateLimitError):
        await client(fake).open_orders("BTCUSDT")


async def test_get_retries_network_errors(fake):
    fake.fail_next("GET", "/fapi/v1/ping", "network")
    c = client(fake)
    assert await c.ping()


async def test_persistent_network_failure_raises(fake):
    for _ in range(3):
        fake.fail_next("GET", "/fapi/v1/ping", "network")
    c = client(fake)
    with pytest.raises(BinanceNetworkError):
        await c.ping()
    assert c.consecutive_failures >= 3


async def test_lost_order_response_is_reconciled_not_resent(fake):
    fake.fail_next("POST", "/fapi/v1/order", "network_after_apply")
    c = client(fake)
    res = await c.new_order(symbol="BTCUSDT", side="BUY", type="MARKET", quantity=0.01, client_order_id="bamt-test-1")
    assert res["_reconciled"] and res["status"] == "FILLED"
    posts = [r for r in fake.requests if r[0] == "POST" and r[1] == "/fapi/v1/order"]
    assert len(posts) == 1  # never re-sent
    assert fake.positions["BTCUSDT"]["amt"] == pytest.approx(0.01)


async def test_failed_order_not_placed_reports_not_found(fake):
    fake.fail_next("POST", "/fapi/v1/order", "network")
    res = await client(fake).new_order(symbol="BTCUSDT", side="BUY", type="MARKET", quantity=0.01,
                                       client_order_id="bamt-test-2")
    assert res["status"] == "NOT_FOUND"
    assert "BTCUSDT" not in fake.positions or fake.positions["BTCUSDT"]["amt"] == 0


async def test_duplicate_client_order_id_rejected_by_exchange(fake):
    c = client(fake)
    await c.new_order(symbol="BTCUSDT", side="BUY", type="MARKET", quantity=0.01, client_order_id="bamt-dup")
    with pytest.raises(BinanceAPIError) as ei:
        await c.new_order(symbol="BTCUSDT", side="BUY", type="MARKET", quantity=0.01, client_order_id="bamt-dup")
    assert ei.value.code == -4116


async def test_protective_order_uses_algo_endpoint(fake):
    c = client(fake)
    r = await c.place_protective_order(symbol="BTCUSDT", side="SELL", kind="STOP_MARKET", trigger_price=29000,
                                       client_id="bamtsl-1")
    assert r["_via"] == "algo" and fake.algo["bamtsl-1"]["closePosition"] == "true"


async def test_protective_order_falls_back_to_classic_when_algo_missing(fake):
    fake.algo_supported = False
    c = client(fake)
    r = await c.place_protective_order(symbol="BTCUSDT", side="SELL", kind="STOP_MARKET", trigger_price=29000,
                                       client_id="bamtsl-2")
    assert r["_via"] == "classic" and fake.orders["bamtsl-2"]["type"] == "STOP_MARKET"
    assert await c.open_algo_orders("BTCUSDT") == []


async def test_invalid_client_order_id_rejected_locally(fake):
    with pytest.raises(ValueError):
        await client(fake).new_order(symbol="BTCUSDT", side="BUY", type="MARKET", quantity=1, client_order_id="bad id!")


def test_client_refuses_production_base():
    with pytest.raises(DemoOnlyViolation):
        BinanceDemoClient("a" * 32, "b" * 32, base_url="https://fapi.binance.com")


def test_no_withdrawal_or_transfer_capability():
    names = [n for n, _ in inspect.getmembers(BinanceDemoClient, inspect.isfunction)]
    assert not any(w in n.lower() for n in names for w in ("withdraw", "transfer"))
    src = inspect.getsource(BinanceDemoClient)
    assert "/sapi/" not in src and "withdraw" not in src.lower().replace("maxwithdraw", "")


def test_credential_format_validation():
    validate_credential_format("A" * 64, "B" * 64)
    for k, s in (("short", "B" * 64), ("A" * 64, "has space " * 8), ("A" * 64, "A" * 64)):
        with pytest.raises(ValueError):
            validate_credential_format(k, s)


def test_rounding_helpers_and_filters():
    assert round_step(0.12345, 0.001) == 0.123
    assert round_step(1.9999, 0.5) == 1.5
    assert round_price(30000.07, 0.1) == pytest.approx(30000.1)
    f = parse_symbol_filters({"symbol": "X", "filters": [{"filterType": "LOT_SIZE", "stepSize": "0.01", "minQty": "0.01", "maxQty": "9"}]})
    assert f["market_step_size"] == 0.01


async def test_stream_client_reconnects_and_notifies():
    events, reconnects = [], []

    class FakeWS:
        def __init__(self, msgs):
            self.msgs = msgs

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

        def __aiter__(self):
            async def gen():
                for m in self.msgs:
                    yield m
                raise ConnectionError("dropped")
            return gen()

    calls = {"n": 0}

    def connect(url):
        assert url.startswith("wss://demo-fstream.binance.com/stream?streams=")
        calls["n"] += 1
        return FakeWS(['{"stream":"btcusdt@aggTrade","data":{"e":"aggTrade","s":"BTCUSDT"}}'])

    async def on_msg(stream, data):
        events.append(stream)

    async def on_rc():
        reconnects.append(1)

    sc = StreamClient(["btcusdt@aggTrade"], on_msg, connect=connect, on_reconnect=on_rc, max_backoff=0.01)
    sc.start()
    for _ in range(200):
        await asyncio.sleep(0.01)
        if len(reconnects) >= 2:
            break
    await sc.stop()
    assert len(events) >= 2 and len(reconnects) >= 1 and sc.reconnects >= 1


def test_stream_client_rejects_production():
    async def noop(*a):
        pass
    with pytest.raises(DemoOnlyViolation):
        StreamClient(["x"], noop, base_url="wss://fstream.binance.com")
