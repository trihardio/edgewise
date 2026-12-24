"""Live prices for the browser from LSE Data: /api/live/ws relays ONE upstream LSE stream to every open tab.

The upstream subscribes the union of the tabs' symbols (ref-counted: a symbol leaves LSE when its last tab drops it),
sends each symbol at most 4 times a second (the newest tick wins), and comes back after a drop with a backoff of
2 s doubling to 5 minutes. Without LSE_API_KEY the socket says {"status": "off", "reason": ...} and closes cleanly;
the browser keeps its 60 s quote poll (ui/src/lib/livefeed.ts). The key is never logged.

Origin policy: app.py's `@app.middleware("http")` Origin check does not run for websockets (an http middleware only
sees the "http" scope), so the handshake checks it here. Browsers always send Origin on a websocket handshake, so a
foreign one is a cross-site page (cross-site websocket hijacking): refused with close code 1008 before accepting. A
missing Origin is a local non-browser client (curl, a script, TestClient), which app.py's http rule lets through too;
it can already read anything on this machine, so it is let in. The Host check (DNS rebinding) is app.py's
TrustedHostMiddleware, which does cover the websocket scope (starlette/middleware/trustedhost.py), tested in
tests/test_lse.py.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import re
import time
from collections import Counter
from datetime import UTC, datetime
from typing import Any, Protocol
from urllib.parse import urlparse

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse

from lemma.data import lse

router = APIRouter(prefix="/api/live")
LOG = logging.getLogger(__name__)
# mirrors app.py's LOCAL_HOSTS (app.py imports this router, so it cannot be imported from here; a test keeps them equal)
LOCAL_HOSTS = {"127.0.0.1", "localhost", "testserver"}
SYMBOL_RE = re.compile(r"[A-Za-z0-9]+:[\w./=^!-]+")  # app.py's SYMBOL_RE
MIN_GAP = 0.25  # seconds between two sends of one symbol: at most 4 a second
MAX_SYMBOLS = 50  # per tab, as /api/quotes
BACKOFF_MIN, BACKOFF_MAX = 2.0, 300.0


class Upstream(Protocol):
    emit: Any
    connected: bool
    reason: str

    async def add(self, symbols: list[str]) -> list[str]: ...  # returns the ones it cannot stream
    def remove(self, symbols: list[str]) -> None: ...


class Hub:
    """The tabs, their symbols and the shared upstream. Runs on the server's event loop only."""

    def __init__(self, upstream: Upstream) -> None:
        self.up = upstream
        upstream.emit = self.tick
        self.tabs: dict[asyncio.Queue, set[str]] = {}
        self.refs: dict[str, int] = {}
        self.coming: Counter[str] = Counter()  # symbols of a subscribe that still waits for the upstream
        self.sent: dict[str, float] = {}
        self.held: dict[str, dict] = {}  # the newest tick of a symbol waiting for its 250 ms slot
        self.clock = time.monotonic

    def join(self, q: asyncio.Queue) -> None:
        self.tabs[q] = set()

    async def leave(self, q: asyncio.Queue) -> None:
        await self.unsubscribe(q, list(self.tabs.get(q, ())))
        self.tabs.pop(q, None)

    async def subscribe(self, q: asyncio.Queue, symbols: list[str]) -> list[str]:
        mine = self.tabs[q]
        new = [s for s in dict.fromkeys(symbols) if s not in mine]
        new, over = new[: max(0, MAX_SYMBOLS - len(mine))], new[max(0, MAX_SYMBOLS - len(mine)):]
        first = [s for s in new if not self.refs.get(s)]
        self.coming.update(new)  # the last other tab on one of them may leave meanwhile: it stays on the stream for this tab
        try:
            bad = set(await self.up.add(first)) if first else set()
        finally:
            self.coming.subtract(new)
        bad.update(over)  # past the cap: the tab polls them instead
        for s in new:
            if s not in bad:
                mine.add(s)
                self.refs[s] = self.refs.get(s, 0) + 1
        return sorted(bad)

    async def unsubscribe(self, q: asyncio.Queue, symbols: list[str]) -> None:
        mine, gone = self.tabs.get(q, set()), []
        for s in symbols:
            if s in mine:
                mine.discard(s)
                self.refs[s] -= 1
                if not self.refs[s]:
                    del self.refs[s]
                    self.held.pop(s, None)
                    self.sent.pop(s, None)
                    if not self.coming[s]:
                        gone.append(s)
        if gone:
            self.up.remove(gone)

    def tick(self, symbol: str, msg: dict) -> None:
        """One upstream tick for a TV symbol: sent now, or held for the symbol's next 250 ms slot."""
        if symbol not in self.refs:
            return
        wait = self.sent.get(symbol, float("-inf")) + MIN_GAP - self.clock()
        if wait <= 0:
            self._send(symbol, msg)
            return
        if symbol not in self.held:
            asyncio.get_running_loop().call_later(wait, self._release, symbol)
        self.held[symbol] = msg

    def _release(self, symbol: str) -> None:
        msg = self.held.pop(symbol, None)
        if msg is not None and symbol in self.refs:
            self._send(symbol, msg)

    def _send(self, symbol: str, msg: dict) -> None:
        self.sent[symbol] = self.clock()
        for q, mine in self.tabs.items():
            if symbol in mine:
                with contextlib.suppress(asyncio.QueueFull):  # a tab that stopped reading loses ticks, not the rest
                    q.put_nowait(msg)


def _norm(s: str) -> str:
    return re.sub(r"[^A-Z0-9.]", "", s.upper())


def _ms(ts: str | None) -> int:
    try:
        d = datetime.fromisoformat(str(ts))
        return int((d if d.tzinfo else d.replace(tzinfo=UTC)).timestamp() * 1000)  # LSE sends UTC
    except (TypeError, ValueError):
        return int(time.time() * 1000)  # a tick without a readable time: when it arrived


class LseUpstream:
    """The one LSE socket (lse-data's `stream_async`), with Lemma's own reconnect loop and backoff: the client's
    `connect()` reconnects at once after a clean close, which could hammer the server."""

    def __init__(self) -> None:
        self.emit: Any = None
        self.names: dict[str, str] = {}  # TV symbol -> stream spelling
        self.back: dict[str, set[str]] = {}  # letters-and-digits of a spelling -> TV symbols
        self.client: Any = None
        self.task: asyncio.Task | None = None
        self.authed = self.connected = False
        self.reason = ""

    async def add(self, symbols: list[str]) -> list[str]:
        bad = []
        for s in symbols:
            name = await asyncio.to_thread(lse.stream_name, s)  # futures and indices may look the spelling up
            if not name:
                bad.append(s)
                continue
            self.names[s] = name
            self.back.setdefault(_norm(name), set()).add(s)
        if self.authed:
            self.client.subscribe([self.names[s] for s in symbols if s in self.names])
        if self.names and (self.task is None or self.task.done()):
            self.task = asyncio.get_running_loop().create_task(self._run())
        return bad

    def remove(self, symbols: list[str]) -> None:
        gone = [self.names.pop(s) for s in symbols if s in self.names]
        for s in symbols:
            for tvs in self.back.values():
                tvs.discard(s)
        self.back = {k: v for k, v in self.back.items() if v}
        still = set(self.names.values())
        drop = [n for n in dict.fromkeys(gone) if n not in still]  # FX:EURUSD and OANDA:EURUSD share EUR/USD
        if self.client is None:
            return
        if not self.names:
            self.client.disconnect()  # nobody watches: the loop ends and the socket closes
        elif self.authed and drop:
            self.client.unsubscribe(drop)

    def _sync(self) -> None:
        """After authentication: the symbols asked for while the socket was opening, and none that left meanwhile."""
        want, have = set(self.names.values()), self.client.subscriptions
        if want - have:
            self.client.subscribe(sorted(want - have))
        if have - want:
            self.client.unsubscribe(sorted(have - want))

    def _on_auth(self) -> None:
        self.authed = self.connected = True
        self.reason = ""
        asyncio.get_running_loop().call_soon(self._sync)  # after the client's own subscribe pass

    def _on_tick(self, tick: Any) -> None:
        for tv in self.back.get(_norm(tick.symbol), ()):
            self.emit(tv, {"symbol": tv, "price": tick.price, "bid": tick.bid, "ask": tick.ask,
                           "volume": tick.volume, "t": _ms(tick.timestamp)})

    async def _run(self) -> None:
        delay = BACKOFF_MIN
        while self.names:
            started = time.monotonic()
            try:
                self.client = lse.stream_client()
                self.client.on("authenticated", self._on_auth)
                self.client.on("error", lambda m: setattr(self, "reason", lse._safe(Exception(m))))
                self.client.subscribe(sorted(set(self.names.values())))  # sent once the socket authenticates
                async for tick in self.client.stream_async([], reconnect=False):
                    self._on_tick(tick)
            except asyncio.CancelledError:
                raise
            except Exception as e:  # noqa: BLE001 - LSEError, network errors: logged, then the backoff
                self.reason = lse._safe(e)
            self.authed = self.connected = False
            if not self.names:
                break
            LOG.warning("LSE live stream ended (%s); reconnecting in %.0f s", self.reason or "closed", delay)
            await asyncio.sleep(delay)
            delay = BACKOFF_MIN if time.monotonic() - started > 60 else min(delay * 2, BACKOFF_MAX)


HUB = Hub(LseUpstream())


def _symbols(msg: Any, key: str) -> list[str]:
    raw = msg.get(key) if isinstance(msg, dict) else None
    return [s for s in raw if isinstance(s, str) and len(s) <= 40 and SYMBOL_RE.fullmatch(s)] \
        if isinstance(raw, list) else []


async def _pump(ws: WebSocket, q: asyncio.Queue) -> None:
    while True:
        await ws.send_text(json.dumps(await q.get()))


@router.websocket("/ws")
async def live_ws(ws: WebSocket) -> None:
    origin = ws.headers.get("origin")
    if origin is not None and urlparse(origin).hostname not in LOCAL_HOSTS:
        await ws.close(code=1008)  # before accept: the handshake is refused
        return
    await ws.accept()
    if not lse.available():
        await ws.send_json({"status": "off", "reason": lse.off_reason()})
        await ws.close(code=1000)
        return
    hub, q = HUB, asyncio.Queue(maxsize=512)
    hub.join(q)
    sender = asyncio.create_task(_pump(ws, q))
    sender.add_done_callback(lambda t: t.cancelled() or t.exception())  # a send to a closed tab ends it quietly
    try:
        await ws.send_json({"status": "on", "connected": hub.up.connected})
        while True:
            try:
                msg = json.loads(await ws.receive_text())
            except ValueError:
                continue  # junk is ignored, not answered
            if add := _symbols(msg, "subscribe"):
                bad = await hub.subscribe(q, add)
                if bad:
                    q.put_nowait({"unavailable": bad})
            if drop := _symbols(msg, "unsubscribe"):
                await hub.unsubscribe(q, drop)
    except WebSocketDisconnect:
        pass
    finally:
        sender.cancel()
        await hub.leave(q)


@router.get("/status")
def live_status() -> JSONResponse:
    on = lse.available()
    return JSONResponse({"lse": on, "reason": HUB.up.reason if on else lse.off_reason(),
                         "connected": HUB.up.connected, "symbols": len(HUB.refs)})
