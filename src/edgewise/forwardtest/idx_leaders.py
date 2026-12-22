"""Two paper books of the steadiest Jakarta winners near their year high (round 19, lab idx52w).

Decided on the close, traded at the next open. A stock may be bought when it trades Rp 1 bn a day, sits in the top tenth by
one-year return divided by its volatility, trends up, closes within 5% of its year high and rose under 20% in five sessions,
and only while over 40% of all stocks are above their 50-day average. A holding is sold after a close more than 2.5 ATR22 under
the highest close of 22 sessions, or under the 100-day average; the first stop is 5 ATR14 under the opening price paid.

- Leaders Book: ten names at 10% each.
- Leaders Five: five names at 20% each; once a holding closes one first-stop distance above its entry, half a slice is added
  and the stop moves up to the entry.

The settings are the written rule of `survivors.json`, not the 40-version average (too small a slice to trade). Indicators run on
prices with dividends (after 10% tax) added back, scaled so that the last row is the quoted price.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from edgewise.forwardtest import idx_panel
from edgewise.forwardtest import stock_book as sb

MIN_VALUE, MIN_PRICE, MIN_ACTIVE, MIN_AGE = 1e9, 60, 0.9, 60
TOP, NEAR_HIGH, MAX_5D, GATE = 0.90, 0.95, 0.20, 0.40
STOP_ATR, TRAIL_ATR = 5.0, 2.5
ADV = 0.05                 # a buy is at most this share of the stock's 20-session average value
DUST = 0.002               # a new holding under this share of the account is not worth a slot


def total_return(p: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """The panel as the rule reads it: C H L with dividends added back (NaN on days without a trade), R quoted close, V volume."""
    ok = (p["volume"] > 0) & (p["high"] > 0) & (p["low"] > 0) & (p["close"] > 0)
    quoted = p["close"].where(ok)
    last = quoted.ffill()
    paid = (p["div"] / p["close"]).where(p["div"] > 0).fillna(0).clip(upper=0.3) * 0.9
    tri = (1 + (last / last.shift(1) - 1).fillna(0) + paid).cumprod()
    scale = tri / tri.iloc[-1] * last.iloc[-1] / last
    return {"C": (quoted * scale), "H": (p["high"] * scale).where(ok), "L": (p["low"] * scale).where(ok), "R": quoted,
            "V": p["volume"].where(ok)}


def features(m: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Everything the rule knows at each close, sessions x stocks. `buy` holds the strength of names that may be bought, else NaN."""
    C, H, L, R = m["C"], m["H"], m["L"], m["R"]
    traded, close, Cf = C.notna(), C.ffill(), C.ffill(limit=60)
    before = close.shift(1)
    before.iloc[0] = close.iloc[0]
    tr = np.fmax(H - L, np.fmax((H - before).abs(), (L - before).abs()))
    atr14, atr22 = (tr.ewm(alpha=1 / n, min_periods=n, ignore_na=True).mean() for n in (14, 22))
    ma50, ma100, ma200 = (Cf.rolling(n, min_periods=int(0.9 * n)).mean() for n in (50, 100, 200))
    value = (R * m["V"]).fillna(0).rolling(20, min_periods=20).mean()
    pool = (traded & (traded.rolling(20, min_periods=20).mean() >= MIN_ACTIVE) & (traded.cumsum() >= MIN_AGE)
            & (R >= MIN_PRICE) & (value >= MIN_VALUE))
    vol = (Cf / Cf.shift(1) - 1).rolling(250, min_periods=200).std()
    rank = ((Cf / Cf.shift(252) - 1) / vol).where(pool).rank(axis=1, pct=True)
    known = traded & ma50.notna()
    breadth = ((Cf > ma50) & known).sum(axis=1) / known.sum(axis=1).clip(lower=1)
    near = Cf / Cf.rolling(250, min_periods=200).max()
    ok = ((rank >= TOP) & (ma50 > ma200) & (close > ma50) & (near >= NEAR_HIGH) & (close / close.shift(5) - 1 < MAX_5D)
          & atr14.notna())
    return {"close": close, "atr14": atr14, "trail": Cf.rolling(22, min_periods=20).max() - TRAIL_ATR * atr22, "ma100": ma100,
            "value": value, "near": near, "buy": rank.where(ok & np.array(breadth > GATE)[:, None]),
            "breadth": breadth.to_frame("breadth")}


def orders(x: pd.DataFrame, L: dict[str, Any], slots: int, pyramid: bool) -> list[dict[str, Any]]:
    """x: one session's features, a row a stock. Sales first, then the add to a winner, then new names, strongest first."""
    eq, held = L["equity"], L["positions"]
    leaving = {o["sym"] for o in L["orders"] if o.get("waits")}
    out: list[dict[str, Any]] = []
    adds: list[dict[str, Any]] = []
    for s, p in held.items():
        if s in leaving or s not in x.index:  # a name that left the panel cannot be judged: it stays, with its stop
            continue
        r = x.loc[s]
        if r["close"] < r["trail"] or r["close"] < r["ma100"]:
            why = "closed under its trailing line" if r["close"] < r["trail"] else "closed under its 100-day average"
            out.append({"sym": s, "sell": 1.0, "at": "open", "why": why})
            leaving.add(s)
        elif pyramid and p["stop"] < p["open"] and r["close"] >= 2 * p["open"] - p["stop"]:
            room = 2 / slots * eq - p["qty"] * r["close"]
            if room > 0:
                adds.append({"sym": s, "buy": 0.5 * p["paid"] / eq, "max_value": float(min(room, ADV * r["value"])),
                             "at": "open", "stop_to_open": True, "why": "a winner: half a slice more, stop up to the entry"})
    cash = L["cash"] + sum(held[s]["qty"] * held[s]["price"] for s in leaving if s in held)
    cash -= sum(min(a["buy"] * eq, a["max_value"]) for a in adds)
    free = slots - len(held) + len(leaving & set(held))
    pick = x.loc[x["buy"].notna() & ~x.index.isin(list(held))].sort_values("buy", ascending=False, kind="stable")
    for s, r in pick.head(max(free, 0)).iterrows():
        money = min(eq / slots, ADV * r["value"], cash)
        if money <= DUST * eq:
            continue
        cash -= money
        adds.append({"sym": s, "buy": 1 / slots, "max_value": float(ADV * r["value"]), "stop_dist": float(STOP_ATR * r["atr14"]),
                     "slots": slots, "at": "open",
                     "why": f"stronger than {r['buy']:.0%} of liquid stocks, {1 - r['near']:.1%} under its year high"})
    return out + adds


@lru_cache(maxsize=1)
def _session(session: pd.Timestamp) -> pd.DataFrame:
    """Both books read the same table, so it is worked out once a session."""
    f = features(total_return(idx_panel.load(session)))
    breadth = f.pop("breadth")
    return pd.DataFrame({k: v.iloc[-1] for k, v in f.items()}).assign(breadth=float(breadth.iloc[-1, 0]))


def _book(rule: str, file: str, tier: str, slots: int, pyramid: bool, halt: float, tested: dict[str, Any]) -> sb.Book:
    return sb.Book(rule=rule, file=file, venue="idx", tier=tier, halt_pct=halt, equity0=100_000_000, tested=tested,
                   decide=lambda session, L: orders(_session(session), L, slots, pyramid))


WINDOW = "2011-01 to 2026-12-21, settings chosen each January"
BOOKS = (
    _book("idx-52w-leaders", "idx_leaders.json", "WIN", 10, False, 42,
          {"year_pct": 37.8, "sharpe": 1.64, "max_drawdown_pct": 33.2, "window": WINDOW}),
    _book("idx-leaders-five", "idx_leaders_five.json", "MOONSHOT", 5, True, 51,
          {"year_pct": 35.8, "sharpe": 1.30, "max_drawdown_pct": 40.7, "window": WINDOW}),
)


def tick(now: float | None = None) -> None:
    for b in BOOKS:
        sb.tick(b, now)


def status() -> list[dict[str, Any]]:
    return [sb.status(b) for b in BOOKS]
