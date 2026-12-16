"""Reconnecting WebSocket client for the Binance USDⓈ-M demo stream host.

Uses the combined-stream form ``wss://demo-fstream.binance.com/stream?streams=a/b/c``.
Binance closes connections after 24 hours and sends pings the ``websockets`` library
answers automatically. On any disconnect the client reconnects with exponential
backoff plus jitter and calls ``on_reconnect`` so consumers (e.g. the order book) can
resynchronise. Connection state and the time of the last message are exposed so the
risk engine can block entries while data is stale.
"""

from __future__ import annotations

import asyncio
import json
import logging
import random
import time
from typing import Awaitable, Callable

from ..config import DEMO_WS_BASE, assert_demo_url

log = logging.getLogger("bamt.binance.ws")

MessageHandler = Callable[[str, dict], Awaitable[None]]


class StreamClient:
    def __init__(
        self,
        streams: list[str],
        on_message: MessageHandler,
        base_url: str = DEMO_WS_BASE,
        on_reconnect: Callable[[], Awaitable[None]] | None = None,
        connect: Callable | None = None,
        max_backoff: float = 60.0,
        path: str = "/stream",
    ):
        self.base_url = assert_demo_url(base_url.rstrip("/"))
        self.streams = list(streams)
        self.on_message = on_message
        self.on_reconnect = on_reconnect
        self._connect = connect
        self.max_backoff = max_backoff
        self.path = path
        self.connected = False
        self.reconnects = 0
        self.last_message_ts: float | None = None
        self.last_error: str | None = None
        self._stop = asyncio.Event()
        self._task: asyncio.Task | None = None

    @property
    def url(self) -> str:
        return assert_demo_url(f"{self.base_url}{self.path}?streams={'/'.join(self.streams)}")

    def status(self) -> dict:
        age = time.time() - self.last_message_ts if self.last_message_ts else None
        return {"connected": self.connected, "reconnects": self.reconnects, "streams": self.streams,
                "last_message_age_s": age, "last_error": self.last_error}

    def start(self) -> None:
        if self._task is None or self._task.done():
            self._stop.clear()
            self._task = asyncio.create_task(self._run())

    async def stop(self) -> None:
        self._stop.set()
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except (asyncio.CancelledError, Exception):
                pass
        self.connected = False

    async def _run(self) -> None:
        connect = self._connect
        if connect is None:
            import websockets

            connect = lambda url: websockets.connect(url, ping_interval=20, ping_timeout=20, max_size=2**23, open_timeout=15)  # noqa: E731
        attempt = 0
        first = True
        while not self._stop.is_set():
            try:
                async with connect(self.url) as ws:
                    self.connected = True
                    self.last_error = None
                    if not first:
                        self.reconnects += 1
                        if self.on_reconnect:
                            await self.on_reconnect()
                    first = False
                    attempt = 0
                    async for raw in ws:
                        self.last_message_ts = time.time()
                        msg = json.loads(raw)
                        stream = msg.get("stream", "")
                        data = msg.get("data", msg)
                        try:
                            await self.on_message(stream, data)
                        except Exception as exc:  # consumer errors must not kill the socket
                            log.exception("stream handler error on %s: %s", stream, exc)
                    self.last_error = "closed by server"
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                self.last_error = f"{type(exc).__name__}: {exc}"
                log.warning("stream disconnected: %s", self.last_error)
            self.connected = False
            if self._stop.is_set():
                break
            delay = min(self.max_backoff, 1.0 * 2**attempt) * (0.5 + random.random() / 2)
            attempt = min(attempt + 1, 10)
            try:
                await asyncio.wait_for(self._stop.wait(), timeout=delay)
            except asyncio.TimeoutError:
                pass
