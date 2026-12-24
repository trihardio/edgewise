"""Early exits: the forward bots close a paper trade before its stop when its reason is gone (Rassam, 2026-12-10:
"make forward bot be able to close early without having to hit SL").

Each rule is decided on a close of the setup's own bar (1h for intraday plans, 1d for swing ones) and acts at the open
of the next broker bar, as a strategy's own exit rule does (exits.py). The stop and the target stay; a rule only ever
closes the trade, it never moves the stop. `Tracker` holds the rules and is the same code in the research walk
(scripts/research/early_exits/) and here, so a rule cannot mean one thing in the test and another on paper.

Which rules run where comes from config/screener.yaml forward_bot.early (only the ones measured to help) and each bot's
settings (one switch, on by default, and one per rule). The trade closes with reason "early" and a `detail` naming the
rule and its numbers.
"""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta
from typing import Any

import pandas as pd

from lemma.data.market import load_ohlcv
from lemma.forwardtest import exits
from lemma.screener import scan

LABELS = {"thesis": "Thesis broken", "stale": "Stale trade", "giveback": "Give-back lock", "regime": "Regime flip",
          "fade": "Momentum fade", "funding": "Funding drag"}
REF = {"crypto": ("BINANCE:BTCUSDT", "BTC"), "idx": ("IDX:COMPOSITE", "IHSG")}  # the regime rule's market
BTC = REF["crypto"][0]
EMA = 50


def _px(x: float) -> str:
    return f"{x:.6g}"


class Tracker:
    """Feed it the setup's bars from the one the trade filled in (bar 0), oldest first; `bar` returns (rule, detail) on
    the first close that ends the trade, else None.

    `rules`: {rule: params}. thesis {edge: far | mid}, stale {bars, min_r}, giveback {at_r, to_r}, regime {} (BTC on the
    same bar size against its 50-bar EMA, having been with the side at the fill bar's close), fade {after_r, closes},
    funding {min_r}. `ref`: the regime rule's reference market (BTC, IHSG). `zone`: the level's [low, high] (limit plans); thesis needs it. `market_fill`: the fill bar's high
    and low count toward the best price only for a market fill (broker._in_trade); its close always counts."""

    def __init__(self, side: str, entry: float, dist: float, rules: dict[str, dict[str, Any]], tf: str,
                 zone: list[float] | None = None, market_fill: bool = False, ref: str = "BTC") -> None:
        self.ref = ref
        self.d, self.entry, self.dist, self.rules, self.tf = (1 if side == "long" else -1), entry, dist, rules, tf
        self.market_fill, self.n, self.best, self.last, self.streak, self.btc0 = market_fill, -1, entry, None, 0, None
        self.edge = None
        if zone and "thesis" in rules:
            lo, hi = float(min(zone)), float(max(zone))
            self.edge = (lo + hi) / 2 if rules["thesis"].get("edge") == "mid" else lo if self.d == 1 else hi
            self.edge_name = ("zone middle" if rules["thesis"].get("edge") == "mid" else
                              "zone bottom" if self.d == 1 else "zone top")

    def r(self, price: float) -> float:
        return self.d * (price - self.entry) / self.dist

    def bar(self, high: float, low: float, close: float, btc: tuple[float, float] | None = None,
            fund_r: float = 0.0) -> tuple[str, str] | None:
        """`btc`: (the reference's close, its 50-bar EMA) at this bar's close, when the regime rule is on: BTC for crypto,
        IHSG for IDX (`ref`). `fund_r`: funding paid so
        far, in R."""
        self.n += 1
        d, ru, tf = self.d, self.rules, self.tf
        if self.n > 0 or self.market_fill:
            self.best = max(self.best, high) if d == 1 else min(self.best, low)
        self.best = max(self.best, close) if d == 1 else min(self.best, close)
        self.streak = self.streak + 1 if self.last is not None and d * (close - self.last) < 0 else 0
        self.last = close
        gain, best = self.r(close), self.r(self.best)
        if btc is not None and self.btc0 is None:
            self.btc0 = d * (btc[0] - btc[1]) > 0
        if self.edge is not None and d * (close - self.edge) < 0:
            return "thesis", f"thesis broken: {tf} close {_px(close)} {'under' if d == 1 else 'above'} {self.edge_name} {_px(self.edge)}"
        if "regime" in ru and btc is not None and self.btc0 and d * (btc[0] - btc[1]) < 0:
            return "regime", (f"regime flip: {self.ref} {tf} close {_px(btc[0])} {'under' if d == 1 else 'above'} its {EMA}-bar "
                              f"EMA {_px(btc[1])}")
        if (x := ru.get("funding")) and fund_r >= x["min_r"] and gain < 0:
            return "funding", f"funding drag: {fund_r:.2f}R paid, {tf} close at {gain:+.2f}R"
        if (x := ru.get("stale")) and self.n == int(x["bars"]) and gain < x["min_r"]:
            return "stale", f"stale: {gain:+.2f}R after {self.n} {tf} bars (needs {x['min_r']:+.2f}R)"
        if (x := ru.get("giveback")) and best >= x["at_r"] and gain <= x["to_r"]:
            return "giveback", f"give-back: reached {best:+.2f}R, {tf} close back at {gain:+.2f}R"
        if (x := ru.get("fade")) and best >= x["after_r"] and self.streak >= int(x["closes"]):
            return "fade", f"momentum fade: {self.streak} {tf} closes against the trade after {best:+.2f}R"
        return None


# ── the live side: which trades, and reading their bars ──────────────────────────────────────────────
def group(p: dict[str, Any]) -> str | None:
    """The rule set a bot trade takes: its limit plan kind ("limit:intraday" / "limit:swing"), or "strategy"."""
    s = p.get("setup") or {}
    if not s.get("bot"):
        return None
    spec = str(s.get("spec") or "")
    return spec if spec.startswith("limit:") else "strategy" if spec.endswith(".yaml") else None


def rules_for(p: dict[str, Any], cfg: dict[str, Any] | None, settings: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """The rules that run on this bot trade: forward_bot.early[market][group] (the measured ones), less those switched
    off in the bot's settings. {} when the layer is off or none applies."""
    g = group(p)
    if not g or not cfg or not settings.get("early", True):
        return {}
    off = {k for k, v in (settings.get("early_rules") or {}).items() if v is False}
    return {k: v or {} for k, v in ((cfg.get(p["market"]) or {}).get(g) or {}).items() if k not in off}


def _tf(p: dict[str, Any]) -> str:
    return (p.get("setup") or {}).get("tf") or ("1d" if (p.get("setup") or {}).get("kind") == "swing" else "1h")


def _closed(symbol: str, tf: str, start: float, now: float) -> pd.DataFrame:
    step = scan.TF_SECONDS[tf]
    df = exits.read(load_ohlcv, symbol, tf, (datetime.fromtimestamp(start, UTC) - timedelta(days=2)).strftime("%Y-%m-%d"))
    return df[(df.index + pd.Timedelta(seconds=step)) <= pd.Timestamp(now, unit="s", tz="UTC")]


def _clock(p: dict[str, Any]) -> tuple[str, int, int, int]:
    """(bar size, its seconds, the grid its bars close on, how late its data can be), as exits._clock."""
    tf = _tf(p)
    step = scan.TF_SECONDS[tf]
    if p["market"] == "crypto":
        return tf, step, step, 0
    return tf, step, (step if step >= 86_400 else min(step, 1_800)), exits.LATE


def due(p: dict[str, Any]) -> float:
    """How far the rules are decided: up to the next time one of the setup's bars can close."""
    _, _, grid, _ = _clock(p)
    return (p.get("early") or {}).get("next") or (p["opened"] // grid + 1) * grid


def check(p: dict[str, Any], now: float, rules: dict[str, dict[str, Any]], fund_8h_pct: float = 0.0) -> float:
    """Decide the rules on every bar of the setup's size that has closed since the fill; the first close that ends the
    trade goes to p["early"] = {t (when it acts), rule, detail} and stays. Returns how far the trade may be walked: the
    next time one of its bars can close (crypto on the clock; stocks wait exits.LATE for Yahoo's late bars).
    `since`: the broker bar the walk had reached when the rules first ran on this trade. A close before it is not acted
    on: those bars were walked without the rules, and closing now on an old reason would be a different rule (D-137).
    Raises when the bars cannot be read; the caller then walks only as far as `due`."""
    e = p.setdefault("early", {"t": None, "next": None, "since": p.get("cursor", p["opened"])})
    if e.get("t") is not None:
        return math.inf
    tf, step, grid, late = _clock(p)
    if now < due(p) + late:  # none of its bars can have closed since the last read
        return due(p)
    df = _closed(p["symbol"], tf, p["opened"], now - late)
    opens = df.index.as_unit("s").asi8.astype(float)
    df = df[opens + step > p["opened"]]  # from the bar the fill was in
    ref = None
    if "regime" in rules and len(df):
        b = exits.read(load_ohlcv, REF[p["market"]][0], tf, (df.index[0] - pd.Timedelta(seconds=step * EMA * 4)).strftime("%Y-%m-%d"))
        b = pd.DataFrame({"c": b["close"], "e": b["close"].ewm(span=EMA, adjust=False).mean()}).reindex(df.index)
        ref = list(zip(b["c"], b["e"], strict=True))
    dist = p.get("dist") or abs(p["entry"] - p["init"]["stop"])
    t = Tracker(p["side"], p["entry"], dist, rules, tf, (p.get("setup") or {}).get("zone"), p.get("type") == "market",
                REF[p["market"]][1])
    perp = p["market"] == "crypto" and p["symbol"].endswith(".P")
    for i, (ts, h, lo, c) in enumerate(zip(df.index, df["high"], df["low"], df["close"], strict=True)):
        close_t = ts.timestamp() + step
        rb = ref[i] if ref and all(math.isfinite(v) for v in ref[i]) else None
        fund = (fund_8h_pct / 100 * p["entry"] * (close_t - p["opened"]) / (8 * 3_600) / dist) if perp else 0.0
        hit = t.bar(float(h), float(lo), float(c), rb, fund)
        if hit and close_t >= e["since"]:
            e.update(t=close_t, rule=hit[0], detail=hit[1])
            return math.inf
    # A crypto bar that should be there and is not is late, so the trade waits. A stock may simply not be trading then.
    e["next"] = ((now - late) // grid + 1) * grid if p["market"] != "crypto" else (
        df.index[-1].timestamp() + 2 * step if len(df) else due(p))
    return e["next"]
