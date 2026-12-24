"""Leveraged Engine A and B on paper (round 19, us_leverage lab, D-217): US index, bond and gold trends held through 2x and 3x funds.

A copy of the lab's `engine.py`, plus the bitcoin sleeve of its `final.py` for B (tests/test_us_engine.py checks both against
the lab's own weights). The rule, on closes:
- Rotation: 36 small momentum books over QQQ, SMH, SPY, TLT and GLD, each at 20% volatility, holdings renewed each week.
- Dips: QQQ, SMH and SPY after a close near the day's low, more when the 2-day RSI is under 20.
- Each part scaled to 20% by its own volatility since 1995, half each, times `size`; book volatility and capital capped.
- B gives 35% of that to bitcoin while it is above its 20, 50, 100 and 200-day averages.
- A position changes only when its exposure moves by 0.2x or ends. Money left over sits in Treasury bills (BIL).
Settings are the lab's January pick for 2027, made on data to 2026-12-21. The funds and BIL trade at the next open; bitcoin
(IBIT) at the next close, as in the test.

The reviewer: about 600 versions were tried, so A's return beyond its five assets (9% a year, t 2.1) may be luck, and B is
mostly A again. Falls of 40% to 50% are normal here.
"""

from __future__ import annotations

import logging
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import bot
from lemma.forwardtest import stock_book as sb
from lemma.forwardtest.coin_rotation import _daily
from lemma.quant.macro import fetch_fred

log = logging.getLogger(__name__)
INDEX = {"NDX": "QQQ", "SOX": "SMH", "SPX": "SPY", "LTB": "TLT", "GLD": "GLD"}  # where each signal is read
FUND = {"NDX": "TQQQ", "SOX": "SOXL", "SPX": "UPRO", "LTB": "TMF", "GLD": "UGL", "BTC": "IBIT"}
LEV = {"NDX": 3.0, "SOX": 3.0, "SPX": 3.0, "LTB": 3.0, "GLD": 2.0, "BTC": 1.0}
WHAT = {"TQQQ": "3x Nasdaq 100", "SOXL": "3x chip stocks", "UPRO": "3x S&P 500", "TMF": "3x long US bonds", "UGL": "2x gold",
        "IBIT": "bitcoin", "BIL": "Treasury bills, money not in use"}
U, EQ = list(INDEX), ["NDX", "SOX", "SPX"]
LOOK = [[252], [21, 63, 126, 252], [63, 126], [126, 252]]
SETS = [U, [*EQ, "GLD"], ["NDX", "LTB", "GLD"]]
BEFORE = bot.ROOT / "config/round19/us_engine_before_funds.csv.gz"  # daily returns 1990 on, up to each fund's first bar
CACHE = bot.ROOT / "data/cache/us_engine/history.parquet"


# ── the rule: exposure to each index by day, from closed days only ──
def ewvol(r: Any, span: int) -> Any:
    return (r ** 2).ewm(span=span).mean() ** 0.5 * 252 ** 0.5


def bookvol(e: pd.DataFrame, r: pd.DataFrame, span: int = 32) -> pd.Series:
    """Yearly volatility of today's holdings on past days, recent days counting most."""
    x, w, a = r[e.columns].fillna(0).to_numpy(), e.to_numpy(), 2 / (span + 1)
    cov, out = np.zeros((w.shape[1],) * 2), np.zeros(len(w))
    for i in range(len(w)):
        cov = (1 - a) * cov + a * np.outer(x[i], x[i])
        out[i] = (w[i] @ cov @ w[i] * 252) ** 0.5
    return pd.Series(out, e.index).replace(0, np.nan)


def rotation(r: pd.DataFrame, cash: pd.Series) -> pd.DataFrame:
    px, c = (1 + r.fillna(0)).cumprod(), (1 + cash.fillna(0)).cumprod()
    ready = r.notna().rolling(260).min().fillna(0) > 0
    week = pd.Series(r.index.to_period("W"), r.index)
    first, total = week.ne(week.shift(1)), 0
    for look in LOOK:
        m = (sum((px / px.shift(n)).div(c / c.shift(n), axis=0) - 1 for n in look) / len(look)).where(ready, -1)
        for s in SETS:
            for top in (1, 2, 9):
                e = ((m[s].rank(axis=1, ascending=False) <= top) & (m[s] > 0)) / ewvol(r[s], 60)
                e = e.reindex(columns=U).fillna(0.0).where(first, np.nan).ffill().fillna(0.0)
                total = total + e.mul((0.2 / bookvol(e, r)).fillna(0), axis=0)
    return total / (len(LOOK) * len(SETS) * 3)


def dips(r: pd.DataFrame, ibs: pd.DataFrame) -> pd.DataFrame:
    e = pd.DataFrame(0.0, r.index, U)
    for u in EQ:
        d = (1 + r[u].fillna(0)).cumprod().diff()
        up, down = d.clip(lower=0).ewm(alpha=0.5).mean(), (-d).clip(lower=0).ewm(alpha=0.5).mean()
        rsi2, b = 100 * up / (up + down), ibs[u]
        score = ((b < 0.1) * 1.0 + (b < 0.2) + (b < 0.3)) / 6 + ((b < 0.2) & (rsi2 < 20)) * 0.5
        e[u] = score * (0.2 / ewvol(r[u], 32)).clip(upper=2)
    return e.fillna(0)


def equal_risk(e: pd.DataFrame, r: pd.DataFrame, cash: pd.Series) -> pd.DataFrame:
    """A part scaled to 20% a year by its own volatility since 1995, known the day before."""
    x = (e.shift(1).fillna(0) * r.sub(cash, axis=0).fillna(0)).sum(axis=1).loc["1995":]
    v = (x ** 2).expanding(500).mean() ** 0.5 * 252 ** 0.5
    return e.mul((0.2 / v).reindex(e.index).shift(1).ffill().fillna(0), axis=0)


def bitcoin(r: pd.Series) -> pd.Series:
    """Share of the 20, 50, 100 and 200-day averages the price is above, at 20% volatility."""
    px = (1 + r.fillna(0)).cumprod().where(r.notna())
    e = (sum((px > px.rolling(n).mean()) * 1.0 for n in (20, 50, 100, 200)) / 4 * (0.2 / ewvol(r, 32))).fillna(0)
    return e.where(e.index >= "2015-07-01", 0)


def hold(e: pd.DataFrame, r: pd.DataFrame, cap: float, step: float = 0.2) -> pd.DataFrame:
    """Exposure to fund weights: the volatility cap, at most all the money, and no trade for a change under `step`."""
    lev = pd.Series(LEV)[e.columns]
    e = e.mul((cap / bookvol(e, r)).clip(upper=1).fillna(0), axis=0)
    e = e.div((e / lev).sum(axis=1).clip(lower=1), axis=0)
    out = e.copy()
    for u in e:
        cur, v = 0.0, e[u].to_numpy()
        q = np.empty(len(v))
        for i, z in enumerate(v):
            if abs(z - cur) >= step or (z == 0 and cur != 0):
                cur = z
            q[i] = cur
        out[u] = q / lev[u]
    return out.rename(columns=FUND)


def parts(r: pd.DataFrame, ibs: pd.DataFrame, cash: pd.Series) -> pd.DataFrame:
    return (equal_risk(rotation(r[U], cash), r[U], cash) + equal_risk(dips(r[U], ibs), r[U], cash)) / 2


def weights_a(base: pd.DataFrame, r: pd.DataFrame) -> pd.DataFrame:
    return hold(base * 3, r, 0.6)


def weights_b(base: pd.DataFrame, r: pd.DataFrame) -> pd.DataFrame:
    return hold((base * (1 - 0.35)).assign(BTC=bitcoin(r["BTC"]) * 0.35).loc["2012":] * 4, r.loc["2012":], 0.8)


# ── live data ──
def inputs(frames: sb.Bars, bills: pd.Series, before: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series]:
    """Daily returns, close-in-range and the T-bill return on US sessions; each fund's own returns win where they exist."""
    days = before.index.union(frames["SPY"].index)
    r = pd.DataFrame(index=days)
    for u, s in INDEX.items():
        own = frames[s]["adj close"].reindex(days).dropna().pct_change().iloc[1:]
        r[u] = pd.concat([before[u].dropna().loc[lambda x, d=own.index[0]: x.index < d], own])
    r["GLD"] = r["GLD"].fillna(0).where(days >= r["GLD"].first_valid_index())
    if "BTC-USD" in frames:
        r["BTC"] = frames["BTC-USD"]["adj close"].reindex(days).pct_change(fill_method=None)
    ibs = pd.DataFrame({u: (f["close"] - f["low"]) / (f["high"] - f["low"]).where(f["high"] > f["low"])
                        for u, f in ((u, frames[INDEX[u]]) for u in EQ)}).reindex(days)
    return r, ibs, (bills / 100 / 252).reindex(days.union(bills.index)).ffill().reindex(days)


def mend_bitcoin(f: pd.DataFrame, session: pd.Timestamp) -> pd.DataFrame:
    """Yahoo loses a bitcoin day now and then (23 December 2026). One hole empties the 200-day average for 200 days, so Binance's
    close fills it: both end the day at 00:00 UTC."""
    px = f["adj close"].reindex(pd.date_range(f.index[0], session))
    lost = px.index[px.isna()]
    if len(lost):
        ask = min(1000, (pd.Timestamp.now("UTC").tz_localize(None) - lost[0]).days + 1)
        px = px.fillna(pd.Series({pd.Timestamp(r[0], unit="ms"): float(r[4]) for r in _daily("BTCUSDT", ask)}))
        if px.isna().any():
            raise RuntimeError(f"no bitcoin price for {px.index[px.isna()][0].date()} at Yahoo or Binance")
        log.warning("Yahoo lost %d bitcoin days, first %s: filled from Binance", len(lost), lost[0].date())
    return px.to_frame()


def fetch(syms: list[str], session: pd.Timestamp) -> sb.Bars:
    """All bars since each fund began. Whole histories come fresh every session, because a dividend rewrites the old prices."""
    frames = {s: f.loc[:session] for s, f in sb.yahoo(syms, pd.Timestamp("1993-01-01")).items()}
    if "BTC-USD" in frames:
        frames["BTC-USD"] = mend_bitcoin(frames["BTC-USD"], session)
    late = [s for s in syms if s not in frames or session not in frames[s]["adj close"].dropna().index]
    if late:
        raise RuntimeError(f"no {session.date()} bar for {', '.join(late)}")
    return frames


def check(frames: sb.Bars) -> None:
    """Compare with the last copy on disk: missing days stop the run, changed past returns are written to the log."""
    new = pd.DataFrame({s: f["adj close"] for s, f in frames.items()})
    if CACHE.exists():
        old = pd.read_parquet(CACHE)
        for s in old.columns.intersection(new.columns):
            o = old[s].dropna()
            gone = o.index.difference(new[s].dropna().index)
            if len(gone):
                raise RuntimeError(f"{s}: {len(gone)} days are missing from the new history, first {gone[0].date()}")
            gap = (new[s].reindex(o.index).pct_change() - o.pct_change()).abs()
            if gap.max() > 0.001:
                log.warning("%s: Yahoo changed the return of %s by %.2f%%", s, gap.idxmax().date(), 100 * gap.max())
        new = new.join(old[old.columns.difference(new.columns)], how="outer")
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    new.to_parquet(CACHE)


@lru_cache(maxsize=2)
def targets(session: pd.Timestamp, coin: bool) -> pd.Series:
    """The fund weights decided at the close of `session`: B's with `coin`, else A's, which never wait for a bitcoin price."""
    if pd.Timestamp.now("UTC").tz_localize(None) < session + pd.Timedelta(days=1):
        raise RuntimeError("bitcoin's UTC day has not closed yet")
    frames = fetch([*INDEX.values(), *(["BTC-USD"] if coin else [])], session)
    check(frames)
    bills = fetch_fred("DTB3").loc[:session]
    if session - bills.index[-1] > pd.Timedelta(days=10):
        raise RuntimeError(f"the T-bill rate stops at {bills.index[-1].date()}")
    r, ibs, cash = inputs(frames, bills, pd.read_csv(BEFORE, index_col=0, parse_dates=True))
    base = parts(r, ibs, cash)
    return (weights_b if coin else weights_a)(base, r).loc[session]


def orders(w: pd.Series, ledger: dict[str, Any]) -> list[dict[str, Any]]:
    """Target weights to orders. Money for bitcoin waits outside BIL until the close, where bitcoin trades.

    The 0.2x step can leave the weights above 100% (a quarter of days, 5% to 8% over). The lab borrowed that at the T-bill rate;
    a cash account cannot, so they are scaled down, as in the reviewer's rebuild.
    """
    w = w / max(1.0, w.sum())
    held = {s: p.get("weight", 0.0) for s, p in ledger["positions"].items()}
    out = [{"sym": s, "at": "close" if s == "IBIT" else "open", "to": round(float(x), 5), "why": f"{WHAT[s]}, target {x:.0%}"}
           for s, x in w.items() if x > 0 or s in held]
    bills = max(0.0, 1 - w.drop("IBIT", errors="ignore").sum() - max(w.get("IBIT", 0.0), held.get("IBIT", 0.0)))
    if bills > 0 or "BIL" in held:
        out.append({"sym": "BIL", "at": "open", "to": round(float(bills), 5), "why": f"{WHAT['BIL']}, target {bills:.0%}"})
    return out


A = sb.Book(rule="us-leveraged-engine-a", file="us_engine_a.json", venue="us", tier="WIN", equity0=100_000.0, ready=5.0,
            decide=lambda d, ledger: orders(targets(d, False), ledger), halt_pct=52,
            tested={"year_pct": 26.6, "sharpe": 0.82, "max_drawdown_pct": 41.7, "window": "2004 to 2026-12-21"})
B = sb.Book(rule="us-leveraged-engine-b", file="us_engine_b.json", venue="us", tier="MOONSHOT", equity0=100_000.0, ready=5.0,
            decide=lambda d, ledger: orders(targets(d, True), ledger), halt_pct=53,
            tested={"year_pct": 40.2, "sharpe": 1.12, "max_drawdown_pct": 42.2, "window": "2018 to 2026-12-21"})


def tick(now: float | None = None) -> None:
    for b in (A, B):
        sb.tick(b, now)


def status() -> list[dict[str, Any]]:
    return [sb.status(b) for b in (A, B)]
