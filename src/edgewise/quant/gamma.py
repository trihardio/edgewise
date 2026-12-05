"""Gamma scalping: a delta-hedged long at-the-money straddle through one session, ten expiries side by side.

Vault: "Gamma scalping" (concept) and "2026-12-05 Gamma scalping, measured" (research). Quant → Models → Gamma scalping.

Model. Black-Scholes with r = q = 0, as in quant/gex.py: over one session r moves a straddle by about 0.02% of its
value, and the default names pay little or no dividend. Time runs in trading years: one session is 1/252, each lane
is a count of trading days to expiry at the open, and IV is annualised over 252 sessions, so the breakeven daily move
is IV / sqrt(252). The whole day's decay is charged to the session (the clock runs only while the market is open);
an overnight gap is never scalped.

Position. Long CONTRACTS straddles (a call and a put) struck at the session's first price, 100 shares each, so each
leg is 1,000 shares. The strike is theoretical: listed strikes sit $1 to $5 apart. The hedge is short the straddle's
delta as set at the last rebalance; it rebalances when |delta - delta hedged| > band (delta per share of straddle).

Per step i (bar i, a Taylor expansion of the straddle value V around the step's start):
  gamma P&L   1/2 Gamma_i dS^2          always >= 0 for a long straddle
  decay       Theta_i dt                always <= 0; with r = q = 0, Theta = -1/2 sigma^2 S^2 Gamma
  band P&L    (Delta_i - Delta hedged) dS   the delta left open inside the band: mean zero, adds noise
  exact       V(S_i+1, T_i+1) - V(S_i, T_i) - Delta hedged * dS   full repricing
exact - (gamma + decay + band) is the expansion's error (third and higher order terms); it shrinks with the step.
Banked at a rebalance = 1/2 Gamma at the previous rebalance x (move since then)^2: what "locked in" means.
Hedge costs = shares traded x cost per share (config/markets.yaml us.slippage_bps of price + us.fees.per_share).
The option's own bid/ask is not charged; it is usually the larger cost.
"""

from __future__ import annotations

import math
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from scipy.special import ndtr

from edgewise.data.market import CACHE, DataError, SourceDown, load_ohlcv
from edgewise.quant.gex import gamma as bs_gamma

YEAR = 252  # sessions a year: T is in trading years and IV is annualised over 252 sessions
LANES = (1, 2, 3, 5, 7, 10, 15, 20, 30, 45)  # trading days to expiry at the open
CONTRACTS = 10  # straddles held: 1,000 shares a leg keeps the lesson's dollars readable
BANDS = {"tight": 0.02, "standard": 0.05, "wide": 0.10}  # |delta - delta hedged| per share of straddle
SYMBOLS = {"NVDA": "NASDAQ:NVDA", "SPY": "AMEX:SPY", "QQQ": "NASDAQ:QQQ", "AAPL": "NASDAQ:AAPL",
           "TSLA": "NASDAQ:TSLA", "MSFT": "NASDAQ:MSFT", "AMZN": "NASDAQ:AMZN", "META": "NASDAQ:META"}
IV_INDEX = {"SPY": ("^VIX", "VIX", "S&P 500"), "QQQ": ("^VXN", "VXN", "Nasdaq 100")}  # 30-day index IV, a proxy
IV_OK = (0.03, 3.0)  # an implied vol outside this is a broken quote, not a market
NY = "America/New_York"
OPEN, CLOSE = "09:30", "16:00"
YAHOO_DAYS = 29  # Yahoo serves 1m bars for the last 30 days only, at most 8 days a request (measured 2026-12-05)
SPLIT = "2016-01-01"  # the daily study's in-sample / out-of-sample cut
ROOT = Path(__file__).resolve().parents[3]


# ── Black-Scholes, r = q = 0 ──────────────────────────────────

def bs(s: Any, k: Any, t: Any, iv: Any) -> dict[str, np.ndarray]:
    """Call and put price and greeks per share; t in years, > 0. Theta is per year and the same for call and put."""
    s, k, t, iv = np.broadcast_arrays(*(np.asarray(x, float) for x in (s, k, t, iv)))
    sd = iv * np.sqrt(t)
    d1 = (np.log(s / k) + 0.5 * sd * sd) / sd
    d2 = d1 - sd
    pdf = np.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi)
    return {"call": s * ndtr(d1) - k * ndtr(d2), "put": k * ndtr(-d2) - s * ndtr(-d1),
            "call_delta": ndtr(d1), "put_delta": ndtr(d1) - 1.0, "gamma": bs_gamma(s, k, t, iv),
            "theta": -s * iv * pdf / (2 * np.sqrt(t)), "vega": s * pdf * np.sqrt(t)}


def straddle(s: Any, k: Any, t: Any, iv: Any) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Value, delta, gamma and theta (per year) of one straddle per share. At expiry (t <= 0): the payoff |S - K|."""
    s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float))
    live = t > 1e-12
    g = bs(s, k, np.where(live, t, 1.0), iv)  # 1.0 only fills the expired slots, replaced below
    return (np.where(live, g["call"] + g["put"], np.abs(s - k)), np.where(live, 2 * g["call_delta"] - 1, np.sign(s - k)),
            np.where(live, 2 * g["gamma"], 0.0), np.where(live, 2 * g["theta"], 0.0))


# ── one lane through one session ──────────────────────────────

def scalp(spot: Any, tau: Any, days: float, iv: float, band: float, cost_per_share: float = 0.0,
          contracts: int = CONTRACTS) -> dict[str, Any]:
    """Delta-hedged long straddle struck at spot[0]. `spot`: n+1 prices (the open, then each step's close); `tau`: share
    of the session gone at each (0 at the open, 1 at the close). Every dollar figure is for the whole position."""
    spot, tau = np.asarray(spot, float), np.asarray(tau, float)
    n = len(spot) - 1
    if n < 1 or len(tau) != n + 1:
        raise ValueError("A session needs at least one step and one clock reading per price.")
    size = contracts * 100
    k = float(spot[0])
    t = (days - tau) / YEAR
    v, d, g, th = straddle(spot, k, t, iv)
    ds, dt = np.diff(spot), -np.diff(t)
    h = np.empty(n + 1)  # delta hedged, held over the step that starts at each point
    h[0] = d[0]
    rebal = np.zeros(n + 1, bool)
    for i in range(1, n):  # the close is a mark, not a trade
        if abs(d[i] - h[i - 1]) > band:
            h[i], rebal[i] = d[i], True
        else:
            h[i] = h[i - 1]
    h[n] = h[n - 1]
    gamma_s = 0.5 * g[:-1] * ds * ds * size
    decay_s = th[:-1] * dt * size
    band_s = (d[:-1] - h[:-1]) * ds * size
    exact_s = (np.diff(v) - h[:-1] * ds) * size
    traded = np.abs(np.diff(h[:n], prepend=0.0)) * size  # shares traded at each point: the opening hedge, then rebalances
    at = np.flatnonzero(rebal)
    prev = np.concatenate([[0], at[:-1]]).astype(int)
    cum_exact = np.concatenate([[0.0], np.cumsum(exact_s)])
    banked = 0.5 * g[prev] * (spot[at] - spot[prev]) ** 2 * size
    gamma, decay, band_pnl, exact = float(gamma_s.sum()), float(decay_s.sum()), float(band_s.sum()), float(exact_s.sum())
    costs = float(traded.sum() * cost_per_share)
    return {
        "days": days, "strike": k, "premium": float(v[0] * size), "rebalances": int(rebal.sum()),
        "gamma": gamma, "decay": decay, "band_pnl": band_pnl, "net": gamma + decay, "approx": gamma + decay + band_pnl,
        "exact": exact, "error": exact - (gamma + decay + band_pnl), "shares_traded": float(traded.sum()),
        "costs": costs, "exact_after_costs": exact - costs,
        "steps": {"gamma": gamma_s, "decay": decay_s, "band": band_s, "exact": exact_s},
        "delta": d, "hedge": h, "rebal": rebal,
        "banks": {"at": at, "banked": banked, "exact": cum_exact[at] - cum_exact[prev]},
    }


def breakeven_move(iv: float) -> float:
    """Daily move (fraction of price) at which a delta-hedged straddle's gamma P&L pays its decay."""
    return iv / math.sqrt(YEAR)


def delivered(spot: np.ndarray, prev_close: float | None, close: float, high: float, low: float) -> dict[str, float | None]:
    """The session's moves as daily fractions: close to close, Parkinson (high/low), and the steps' own realised move."""
    r = np.diff(np.log(spot))
    return {"close_to_close": abs(math.log(close / prev_close)) if prev_close else None,
            "parkinson": math.log(high / low) / math.sqrt(4 * math.log(2)),
            "intraday": float(np.sqrt(np.sum(r * r)))}


# ── bars ──────────────────────────────────────────────────────

def _lse() -> Any:
    """The LSE Data module when it is installed and keyed, else None (nothing here needs it)."""
    try:
        from edgewise.data import lse
    except ImportError:
        return None
    try:
        return lse if lse.available() else None
    except Exception:  # noqa: BLE001 - a half-configured key must not break the free path
        return None


def regular(df: pd.DataFrame) -> pd.DataFrame:
    """Regular-session bars only (09:30 to 16:00 New York), indexed in New York time."""
    df = df.copy()
    df.index = pd.DatetimeIndex(df.index).tz_convert(NY)
    return df.between_time(OPEN, CLOSE, inclusive="left")


def yahoo_minutes(symbol: str, today: date) -> pd.DataFrame:
    """Every regular-session 1m bar Yahoo serves (the last 30 days), asked in Monday-aligned weeks. Weeks that are over
    are cached on disk by load_ohlcv; the current week and the clipped first week are asked fresh."""
    first = today - timedelta(days=YAHOO_DAYS)
    start, frames = first - timedelta(days=first.weekday()), []
    while start <= today:
        end = start + timedelta(days=7)
        lo = max(start, first)
        try:
            frames.append(load_ohlcv(symbol, "1m", start=lo.isoformat(), end=end.isoformat(),
                                     use_cache=lo == start and end <= today))
        except SourceDown:
            raise
        except DataError:
            pass  # a week with no session in it
        start = end
    if not frames:
        raise DataError(f"Yahoo returned no 1m bars for {symbol} in the last 30 days.")
    df = pd.concat(frames)
    return regular(df[~df.index.duplicated()].sort_index())


def minutes(symbol: str, today: date) -> tuple[pd.DataFrame, str, int]:
    """(regular-session bars, source name, bar seconds) for every session of the last 30 days: Yahoo 1m. The session
    list comes from here whichever source draws the session."""
    return yahoo_minutes(symbol, today), "Yahoo 1m", 60


def fine_session(symbol: str, day: date) -> tuple[pd.DataFrame, str, int] | None:
    """LSE 15-second candles of one session when the key is set and lse.bars serves 15s, else None. One day per read:
    LSE answers at most 5,000 rows, and a 15s day with extended hours is 3,840. LSE adjusts for splits only."""
    lse = _lse()
    if lse is None:
        return None
    try:
        df, src = lse.bars(symbol, "15s", start=day.isoformat(), end=(day + timedelta(days=1)).isoformat())
    except Exception:  # noqa: BLE001 - the free 1m bars stand in, never fail on the paid source
        return None
    if src != getattr(lse, "SOURCE", "LSE Data"):
        return None  # lse.bars fell back to load_ohlcv: the free 1m bars are used instead
    df = regular(df)
    df = df[df.index.date == day]
    return (df, f"{src} 15s", 15) if len(df) else None


def session_points(bars: pd.DataFrame, bar_seconds: int) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """One day's bars → (spot, tau, times): the first bar's open, then each bar's close; tau from the clock, so a gap
    in the bars is a longer step and a half day still runs 0 to 1."""
    if bars.empty:
        raise DataError("No bars in that session.")
    step = pd.Timedelta(seconds=bar_seconds)
    ends = bars.index + step
    span = (ends[-1] - bars.index[0]).total_seconds()
    tau = np.concatenate([[0.0], (ends - bars.index[0]).total_seconds().to_numpy() / span])
    spot = np.concatenate([[float(bars["open"].iloc[0])], bars["close"].to_numpy(float)])
    times = [bars.index[0].strftime("%H:%M:%S"), *(e.strftime("%H:%M:%S") for e in ends)]
    return spot, tau, times


def cost_per_share(price: float) -> tuple[float, str]:
    """Hedge cost per share traded, from config/markets.yaml (slippage in bps of price plus the per-share fee)."""
    us = yaml.safe_load((ROOT / "config" / "markets.yaml").read_text())["us"]
    bps, fee = float(us.get("slippage_bps", 0)), float(us.get("fees", {}).get("per_share", 0))
    return price * bps / 1e4 + fee, f"{bps:g} bps slippage + ${fee:g}/share fee (config/markets.yaml, us)"


# ── implied vol: never invented ───────────────────────────────

def index_iv(key: str, day: date) -> dict[str, Any] | None:
    """VIX or VXN close of the session before `day`, a proxy for SPY or QQQ 30-day ATM IV (known before the open)."""
    if key not in IV_INDEX:
        return None
    from edgewise.quant.data import closes

    yahoo, name, index = IV_INDEX[key]
    s = closes(yahoo)
    s = s[s.index < pd.Timestamp(day)]
    if s.empty:
        return None
    return {"iv": float(s.iloc[-1]) / 100, "source": f"{name} close {s.index[-1].date().isoformat()}",
            "note": f"{index} 30-day implied vol, a proxy for {key}; it sits above at-the-money IV by the skew.",
            "of_session": True}


def chain_iv(key: str) -> dict[str, Any]:
    """At-the-money IV of the expiry nearest 30 calendar days now: LSE when keyed, else Yahoo's option chain (mean of the
    call and put at the strike nearest spot). It is today's implied vol, not a past session's."""
    lse = _lse()
    if lse is not None:
        try:
            # rows per docs/api.md GET /v3/options/chain: strike, dte, iv and greeks_underlying_price per contract
            rows = [r for r in lse.options_chain(key, max_dte=60)
                    if r.get("iv") and r.get("strike") and r.get("greeks_underlying_price")]
            spot = float(rows[0]["greeks_underlying_price"])
            dte = min({int(r["dte"]) for r in rows}, key=lambda x: abs(x - 30))
            near = [r for r in rows if int(r["dte"]) == dte]
            k = min((float(r["strike"]) for r in near), key=lambda x: abs(x - spot))
            at = [r for r in near if float(r["strike"]) == k]
            iv = sum(float(r["iv"]) for r in at) / len(at)
            if IV_OK[0] < iv < IV_OK[1]:  # an IV quoted in percent lands outside and falls back
                return {"iv": iv, "source": f"LSE option chain, {dte}-day ATM, greeks of {str(at[0].get('greeks_at'))[:10]}",
                        "of_session": False, "note": "Today's implied vol, not that session's (LSE greeks are a session old)."}
        except Exception:  # noqa: BLE001, S110 - any shape or key problem: fall back to the free chain
            pass
    # Yahoo's option list comes back empty now and then (seen 2026-12-06 00:26, fine a minute later): ask twice, then use
    # the last good reading saved on disk, labelled with its time; never an invented IV
    import json

    saved = CACHE / "gamma-iv.json"
    last = json.loads(saved.read_text()) if saved.exists() else {}
    err: Exception | None = None
    for _ in range(2):
        try:
            got = _yahoo_iv(key)
            saved.parent.mkdir(parents=True, exist_ok=True)
            saved.write_text(json.dumps({**last, key: {**got, "asof": pd.Timestamp.now(tz="UTC").isoformat(timespec="minutes")}}))
            return got
        except DataError as e:
            err = e
    if key in last:
        old = last[key]
        return {"iv": old["iv"], "source": f"{old['source']}, last good reading {old['asof'][:16].replace('T', ' ')} UTC",
                "of_session": False, "note": f"Yahoo did not answer just now ({err}); this is its last good reading."}
    raise err or DataError(f"Yahoo lists no option expiries for {key}.")


def _yahoo_iv(key: str) -> dict[str, Any]:
    import yfinance as yf

    from edgewise.quant.data import closes

    tk = yf.Ticker(key)
    today = date.today()
    exps = [(abs((date.fromisoformat(e) - today).days - 30), e) for e in tk.options]
    if not exps:
        raise DataError(f"Yahoo lists no option expiries for {key}.")
    _, expiry = min(exps)
    ch = tk.option_chain(expiry)
    spot = float(ch.underlying.get("regularMarketPrice") or closes(key).iloc[-1])
    ivs = []
    for df in (ch.calls, ch.puts):
        row = df.iloc[(df["strike"] - spot).abs().argsort()[:1]]
        iv = float(row["impliedVolatility"].iloc[0])
        if IV_OK[0] < iv < IV_OK[1]:
            ivs.append(iv)
    if not ivs:
        raise DataError(f"Yahoo's {key} chain has no usable at-the-money implied vol for {expiry}.")
    return {"iv": sum(ivs) / len(ivs), "source": f"Yahoo option chain, {expiry} ATM",
            "of_session": False, "note": "Today's implied vol, not that session's."}


# ── the variance risk premium, measured ──────────────────────

def _naive(s: pd.Series) -> pd.Series:
    """Daily series keyed by plain dates (Yahoo daily bars carry UTC midnight, index closes carry none)."""
    i = pd.DatetimeIndex(s.index)
    return pd.Series(s.to_numpy(), index=(i.tz_localize(None) if i.tz is not None else i).normalize())


def _stats(x: np.ndarray) -> dict[str, Any]:
    x = x[np.isfinite(x)]
    if not len(x):
        return {"n": 0, "win_rate": None, "mean": None, "median": None}
    return {"n": len(x), "win_rate": float((x > 0).mean()), "mean": float(x.mean()), "median": float(np.median(x))}


def study_daily(close: pd.Series, iv_index: pd.Series, iv_scale: float = 1.0, hold: int = 21,
                split: str = SPLIT) -> dict[str, Any]:
    """SPY daily closes, hedged once a day, IV = iv_scale x the index close that day (the 30-day IV proxy).
    One session: buy a `hold`-day ATM straddle at close t, hedge, mark at close t+1 at the same IV (no vega P&L).
    To expiry: the same straddle hedged at every close until it expires `hold` sessions later (windows overlap).
    P&L in % of the premium paid. Only closes known at each decision are used."""
    df = pd.concat({"s": _naive(close), "v": _naive(iv_index)}, axis=1, join="inner").dropna()
    s, iv = df["s"].to_numpy(float), df["v"].to_numpy(float) / 100 * iv_scale
    idx = df.index
    t0 = hold / YEAR
    v0, d0, _, _ = straddle(s[:-1], s[:-1], t0, iv[:-1])
    v1, _, _, _ = straddle(s[1:], s[:-1], t0 - 1 / YEAR, iv[:-1])
    one = (v1 - v0 - d0 * (s[1:] - s[:-1])) / v0 * 100
    beat = np.abs(np.log(s[1:] / s[:-1])) > iv[:-1] / math.sqrt(YEAR)

    m = len(s) - hold
    path = np.stack([s[j:j + m] for j in range(hold + 1)], axis=1)  # m x (hold+1)
    k, sig = s[:m], iv[:m]
    prem = straddle(k, k, t0, sig)[0]
    hedge = np.zeros(m)
    for j in range(hold):
        _, dj, _, _ = straddle(path[:, j], k, (hold - j) / YEAR, sig)
        hedge += dj * (path[:, j + 1] - path[:, j])
    expiry = (np.abs(path[:, hold] - k) - prem - hedge) / prem * 100

    cut = pd.Timestamp(split)  # a window counts as in-sample when it ends before the cut, out-of-sample when it starts on or after
    return {
        "iv_scale": iv_scale, "hold": hold, "first": str(idx[0].date()), "last": str(idx[-1].date()), "split": split,
        "one_session": {"all": _stats(one), "in_sample": _stats(one[idx[1:] < cut]),
                        "out_of_sample": _stats(one[idx[:-1] >= cut]), "move_beat_breakeven": float(beat.mean())},
        "to_expiry": {"all": _stats(expiry), "in_sample": _stats(expiry[idx[hold:hold + m] < cut]),
                      "out_of_sample": _stats(expiry[idx[:m] >= cut])},
    }


def study_sessions(bars: pd.DataFrame, bar_seconds: int, iv_index: pd.Series, band: float = 0.0,
                   lanes: tuple[int, ...] = LANES) -> dict[str, Any]:
    """Every intraday session in `bars`, IV = the index close of the session before (known at the open). Per lane:
    exact P&L of the hedged straddle in % of premium; in-sample = first half of the sessions, out-of-sample = the rest."""
    rows = []
    days = sorted(set(bars.index.date))
    for day in days:
        prior = iv_index[iv_index.index < pd.Timestamp(day)]
        if prior.empty:
            continue
        iv = float(prior.iloc[-1]) / 100
        spot, tau, _ = session_points(bars[bars.index.date == day], bar_seconds)
        r = np.diff(np.log(spot))
        row = {"date": day.isoformat(), "iv": iv, "realised": float(np.sqrt(np.sum(r * r) * YEAR))}
        for n in lanes:
            res = scalp(spot, tau, n, iv, band)
            row[n] = res["exact"] / res["premium"] * 100
        rows.append(row)
    if not rows:
        raise DataError("No intraday session has an implied vol from the session before it.")
    half = len(rows) // 2
    out: dict[str, Any] = {"sessions": len(rows), "first": rows[0]["date"], "last": rows[-1]["date"],
                           "split": rows[half]["date"] if half < len(rows) else None, "band": band,
                           "realised_beat_iv": float(np.mean([r["realised"] > r["iv"] for r in rows])), "lanes": []}
    for n in lanes:
        x = np.array([r[n] for r in rows])
        out["lanes"].append({"days": n, "all": _stats(x), "in_sample": _stats(x[:half]), "out_of_sample": _stats(x[half:])})
    return out


# ── what the page gets ───────────────────────────────────────

def _r(a: Any, d: int = 2) -> list[float]:
    return [round(float(x), d) for x in np.asarray(a, float)]


def session(key: str, bars: pd.DataFrame, source: str, bar_seconds: int, day: date, iv: float, iv_sourced: dict | None,
            band_key: str, daily: pd.DataFrame | None = None, max_points: int = 390) -> dict[str, Any]:
    """One session through every lane, cut to at most `max_points` steps for the page (sums inside each bucket, running
    totals at bucket ends). `daily`: daily bars around the day, for the close-to-close move."""
    day_bars = bars[bars.index.date == day]
    spot, tau, times = session_points(day_bars, bar_seconds)
    n = len(spot) - 1
    k = max(1, math.ceil(n / max_points))
    starts, ends = np.arange(0, n, k), np.append(np.arange(0, n, k), n)
    band = BANDS[band_key]
    cps, cost_note = cost_per_share(float(spot[0]))
    prev_close = close = None
    if daily is not None and not daily.empty:
        dd = _naive(daily["close"])
        before, on = dd[dd.index < pd.Timestamp(day)], dd[dd.index == pd.Timestamp(day)]
        prev_close = float(before.iloc[-1]) if len(before) else None
        close = float(on.iloc[0]) if len(on) else None
    moves = delivered(spot, prev_close, close or float(spot[-1]), float(day_bars["high"].max()), float(day_bars["low"].min()))
    lanes = []
    for n_days in LANES:
        r = scalp(spot, tau, n_days, iv, band, cps)
        cum = {name: np.concatenate([[0.0], np.cumsum(r["steps"][name])])[ends] for name in ("gamma", "decay", "exact")}
        at = r["banks"]["at"]
        lanes.append({
            **{f: round(float(r[f]), 2) for f in ("premium", "gamma", "decay", "net", "band_pnl", "approx", "exact", "error",
                                                    "costs", "exact_after_costs", "shares_traded")},
            "days": n_days, "rebalances": r["rebalances"],
            "field": _r(np.add.reduceat(r["steps"]["gamma"], starts), 4),
            "rebal": [int(x) for x in np.add.reduceat(r["rebal"][1:].astype(int), starts) > 0],
            "cum": {name: _r(v) for name, v in cum.items()},
            "banks": [{"b": math.ceil(j / k), "time": times[j], "spot": round(float(spot[j]), 4),
                       "banked": round(float(b), 4), "exact": round(float(e), 2)}
                      for j, b, e in zip(at, r["banks"]["banked"], r["banks"]["exact"], strict=True)],
        })
    return {
        "symbol": key, "ticker": SYMBOLS.get(key, key), "date": day.isoformat(), "source": source,
        "bar_seconds": bar_seconds, "steps": n, "stride": k, "strike": round(float(spot[0]), 4),
        "open": round(float(spot[0]), 4), "close": round(float(spot[-1]), 4), "prev_close": prev_close,
        "iv": {"value": iv, "sourced": iv_sourced, "override": iv_sourced is None or abs(iv - iv_sourced["iv"]) > 1e-9},
        "band": {"key": band_key, "value": band}, "bands": BANDS,
        "size": {"contracts": CONTRACTS, "shares_per_leg": CONTRACTS * 100}, "cost": {"per_share": round(cps, 4), "note": cost_note},
        "model": {"r": 0.0, "q": 0.0, "year": YEAR, "position": "long ATM straddle struck at the first price"},
        "delivered": {"breakeven": breakeven_move(iv), **moves},
        "times": [times[j] for j in ends], "spot": _r(spot[ends], 4), "lanes": lanes,
    }
