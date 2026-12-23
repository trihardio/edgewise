"""Features and the trade simulator for the IDX brief. Everything at row `t` uses bars up to and including `t` only.

features(): wide frames (date x ticker) from daily bars. Names:
  ret1 / ret5 / ret20   close against 1 / 5 / 20 sessions back
  clv                   where the close sits in the day's range (0 = low, 1 = high)
  rvol                  volume against its 20-session average including today (TradingView's Volume MA)
  d20 / d50             close against MA20 / MA50
  hi20                  close against the highest high of the 20 sessions BEFORE today (> 0 = breakout)
  pos60                 where the close sits in the 60-session range
  atrp                  ATR(14) as a share of the close
  gap / body            today's open against yesterday's close; close against open
  flow5 / flow20        Chaikin money flow: sum((2*clv-1) * value) / sum(value). A free stand-in for broker flow.
  cost_gap              close against the Position Cost Distribution's average cost (125 sessions, shares outstanding).
                        The average of that distribution has a closed form: each session it moves toward the day's
                        mid price by volume / shares (ta/cost_distribution.py spreads volume evenly over high-low).
  value20               median traded value of the last 20 sessions (rupiah), the liquidity measure
  liquid                True where a stock is tradeable that day (see `liquid_mask`)

simulate(): one long trade from the next session's open with IDX rules: one tick of slippage each way, fees from
config/markets.yaml, no fill when the open is at the upper auto-rejection limit, no trade when the open is already
through the stop or the target, and when a bar touches both stop and target the stop is taken (worst case).
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

PCD_WINDOW = 125
MIN_VALUE = 10e9  # Rp10B median daily value: about the 130 most liquid names in Nov 2026
MIN_PRICE = 100.0  # below Rp100 one tick is 1% or more of the price


def tick(price: Any, bands: list[dict[str, Any]]) -> Any:
    """IDX tick size for a price or an array of prices (bands from config/markets.yaml → idx.tick_size_bands)."""
    p = np.asarray(price, dtype=float)
    conds = [p < b["below"] for b in bands if b["below"] is not None]
    vals = [float(b["tick"]) for b in bands if b["below"] is not None]
    return np.select(conds, vals, default=float(bands[-1]["tick"]))


def ara_pct(price: Any, cfg_idx: dict[str, Any]) -> Any:
    """Upper auto-rejection limit in % for a reference price (today's bands; older years differed slightly)."""
    p = np.asarray(price, dtype=float)
    bands = [b for b in cfg_idx["auto_rejection"]["bands"] if "ara_pct" in b]
    conds = [p <= b["max"] for b in bands if b["max"] is not None]
    vals = [float(b["ara_pct"]) for b in bands if b["max"] is not None]
    return np.select(conds, vals, default=float(bands[-1]["ara_pct"]))


def cost_mean(high: pd.DataFrame, low: pd.DataFrame, turnover: pd.DataFrame,
              window: int = PCD_WINDOW) -> pd.DataFrame:
    """Average cost of the Position Cost Distribution over the last `window` sessions, for every date and stock.
    `turnover` = each session's volume over the shares outstanding (same share basis for both)."""
    mid = ((high + low) / 2).to_numpy(dtype=float)
    raw = turnover.reindex(index=high.index, columns=high.columns).to_numpy(dtype=float)
    s = np.where(np.isfinite(raw).any(axis=0), 1.0, np.nan)  # a stock with no turnover at all has no cost
    turn = np.clip(np.nan_to_num(raw, nan=0.0), 0.0, 1.0)
    turn[np.isnan(mid)] = 0.0
    mid0 = np.nan_to_num(mid, nan=0.0)
    n = len(mid)
    acc = np.zeros_like(mid0)
    surv = np.ones_like(mid0)  # share of holdings older than the bars walked so far
    for k in range(window - 1):  # newest bar first: bars t, t-1, ... t-(window-2) hand over volume / shares
        r = np.vstack([np.zeros((k, mid0.shape[1])), turn[: n - k]]) if k else turn
        m = np.vstack([np.zeros((k, mid0.shape[1])), mid0[: n - k]]) if k else mid0
        acc += surv * r * m
        surv *= 1 - r
    k = window - 1  # the window's first bar holds everything that never traded since
    first = pd.DataFrame(mid, index=high.index, columns=high.columns).ffill().shift(k).to_numpy(dtype=float)
    out = acc + surv * first
    out[:k] = np.nan
    out[:, ~np.isfinite(s) | (s <= 0)] = np.nan
    return pd.DataFrame(out, index=high.index, columns=high.columns)


def liquid_mask(price: pd.DataFrame, volume: pd.DataFrame, value: pd.DataFrame, min_value: float = MIN_VALUE,
                min_price: float = MIN_PRICE) -> pd.DataFrame:
    """`price` is the price that actually traded that day (unadjusted), so the price floor means what it says."""
    med = value.rolling(20, min_periods=15).median()
    traded = (volume > 0).rolling(5, min_periods=5).sum() == 5  # traded on each of the last 5 sessions
    return (med >= min_value) & (price >= min_price) & traded


def features(p: dict[str, pd.DataFrame], shares: pd.Series | None = None) -> dict[str, pd.DataFrame]:
    """`p` is data.panel(). With the exchange's summaries it also holds value, freq, fbuy, fsell and listed, which
    add: fflow5 / fflow20 (foreign net buying as a share of value traded), fpart (foreign share of volume) and
    ticket (average trade size against its own 20-session median: a big-order gauge)."""
    o, h, lo, c, v = p["open"], p["high"], p["low"], p["close"], p["volume"]
    prev = c.shift(1)
    rng = (h - lo).where(h > lo)
    clv = ((c - lo) / rng).fillna(0.5).where(c.notna())
    value = p["value"] if "value" in p else c * v
    raw_close = p.get("raw_close", c)
    tr = pd.concat([h - lo, (h - prev).abs(), (lo - prev).abs()], keys=range(3)).groupby(level=1).max()
    tr = tr.reindex(c.index)
    signed = (2 * clv - 1) * value
    f = {
        "ret1": c / prev - 1, "ret5": c / c.shift(5) - 1, "ret20": c / c.shift(20) - 1,
        "clv": clv, "rvol": v / v.rolling(20, min_periods=15).mean(),
        "d20": c / c.rolling(20, min_periods=20).mean() - 1, "d50": c / c.rolling(50, min_periods=50).mean() - 1,
        "hi20": c / h.shift(1).rolling(20, min_periods=20).max() - 1,
        "pos60": (c - lo.rolling(60, min_periods=40).min())
                 / (h.rolling(60, min_periods=40).max() - lo.rolling(60, min_periods=40).min()),
        "atrp": tr.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean() / c,
        "gap": o / prev - 1, "body": c / o - 1,
        "flow5": signed.rolling(5, min_periods=5).sum() / value.rolling(5, min_periods=5).sum(),
        "flow20": signed.rolling(20, min_periods=15).sum() / value.rolling(20, min_periods=15).sum(),
        "value20": value.rolling(20, min_periods=15).median(),
        "liquid": liquid_mask(raw_close, v, value),
    }
    if "listed" in p:  # shares listed on each day: the point-in-time base for turnover
        f["cost_gap"] = c / cost_mean(h, lo, p["raw_volume"] / p["listed"].where(p["listed"] > 0)) - 1
    elif shares is not None:
        f["cost_gap"] = c / cost_mean(h, lo, v / shares.reindex(c.columns)) - 1
    if "fbuy" in p:
        fnet = (p["fbuy"] - p["fsell"]) * raw_close  # rupiah, a proxy: the exchange publishes shares only
        f["fnet"] = fnet
        f["fflow5"] = fnet.rolling(5, min_periods=5).sum() / value.rolling(5, min_periods=5).sum()
        f["fflow20"] = fnet.rolling(20, min_periods=15).sum() / value.rolling(20, min_periods=15).sum()
        f["fpart"] = ((p["fbuy"] + p["fsell"]) / (2 * p["raw_volume"].where(p["raw_volume"] > 0))
                      ).rolling(20, min_periods=10).mean()
        size = value / p["freq"].where(p["freq"] > 0)
        f["ticket"] = size / size.rolling(20, min_periods=10).median().shift(1)
    return f


def simulate(bars: dict[str, np.ndarray], i: int, stop: float, target: float | None, max_days: int,
             cfg_idx: dict[str, Any]) -> dict[str, Any] | None:
    """One long trade decided on bar `i` (its close is the last thing known), entered at the open of bar i+1.

    `bars`: open/high/low/close arrays for one stock. Returns None when there is no next bar (not resolvable yet),
    otherwise a dict with `filled` False and a reason, or the trade: entry, exit, days held, why it ended, net return
    after fees and slippage, and R (net profit per share over the planned risk per share)."""
    o, h, lo, c = bars["open"], bars["high"], bars["low"], bars["close"]
    n = len(c)
    if i + 1 >= n or not np.isfinite(o[i + 1]):
        return None
    bands = cfg_idx["tick_size_bands"]
    fees = cfg_idx["fees"]
    slip = int(cfg_idx.get("slippage_ticks", 1))
    ref, op = float(c[i]), float(o[i + 1])
    limit_up = ref * (1 + float(ara_pct(ref, cfg_idx)) / 100)
    if op >= limit_up - float(tick(limit_up, bands)):
        return {"filled": False, "why": "open at the upper auto-rejection limit: no fill"}
    if op <= stop:
        return {"filled": False, "why": "open at or below the stop: plan void"}
    if target is not None and op >= target:
        return {"filled": False, "why": "open at or above the target: nothing left"}
    entry = op + slip * float(tick(op, bands))
    risk = entry - stop
    exit_px, why, days = None, "", 0
    for k in range(1, max_days + 1):
        j = i + k
        if j >= n or not np.isfinite(c[j]):
            return None  # the trade is still open at the end of the data
        days = k
        if lo[j] <= stop:  # stop first when a bar touches both: worst case
            raw = min(stop, float(o[j])) if k > 1 else stop
            exit_px, why = raw - slip * float(tick(raw, bands)), "stop"
            break
        if target is not None and h[j] >= target:
            exit_px, why = (max(target, float(o[j])) if k > 1 else target), "target"  # a resting limit sell
            break
        if k == max_days:
            raw = float(c[j])
            exit_px, why = raw - slip * float(tick(raw, bands)), "time"
    assert exit_px is not None
    cost_in = entry * (1 + fees["buy_pct"] / 100)
    cash_out = exit_px * (1 - fees["sell_pct"] / 100)
    return {"filled": True, "entry": entry, "exit": exit_px, "days": days, "why": why,
            "ret": cash_out / cost_in - 1, "r": (cash_out - cost_in) / risk if risk > 0 else np.nan}
