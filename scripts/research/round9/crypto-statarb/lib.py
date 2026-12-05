"""Round 9, crypto stat arb: daily perp panel, real funding, costs, the shared trade P&L and the metrics.

Data (read-only, built in earlier rounds, see scripts/research/crypto_perp_data.py):
  data/cache/binance_vision/perp_1h/<SYM>.parquet   Binance USDT-M perp 1h klines from data.binance.vision, every coin perp
                                                    ever listed (delisted included), zero-volume hours dropped on load.
  data/cache/binance_vision/funding_archive|funding/<SYM>.parquet   every funding settlement (rate, a fraction).
Daily bars = the 1h bars of each UTC day (open = first traded hour's open, close = last hour's close).

Holdout guard: every bar and funding row is cut to < `end` right after loading. Design code always uses CUT
(2024-07-01); only holdout_look.py passes a later end, and it refuses to run without --i-am-the-main-session.

Costs (config/markets.yaml crypto, as the engine's Costs.from_spec reads them; src/edgewise/backtest/batch.py tier rule):
taker fee 0.05% a side on Binance perps; slippage 2 bps a side for BTC and ETH (majors), 10 bps for every other coin
(alts). Applied on EVERY leg at entry and exit. Funding: the real settled rate on each leg while held, longs pay a
positive rate, shorts receive it (Binance convention), on the leg's notional at that day's open.
2x costs: fees and slippage doubled; funding PAID doubled, funding received kept (pessimistic, fixed before the run).
"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "src"))
CACHE = ROOT / "data" / "cache" / "binance_vision"
OUT = ROOT / "data" / "results" / "research" / "round9" / "crypto-statarb"
OUT.mkdir(parents=True, exist_ok=True)
CUT = pd.Timestamp("2024-07-01", tz="UTC")
FULL_END = pd.Timestamp("2026-11-01", tz="UTC")  # crypto_perp_data.END: last complete month in the cache
MAJORS = {"BTCUSDT", "ETHUSDT"}

_mk = yaml.safe_load((ROOT / "config" / "markets.yaml").read_text())["crypto"]
FEE = float(_mk["fees"]["perp_taker_pct"]) / 100            # 0.0005 a side
SLIP = {k: float(v) / 10_000 for k, v in _mk["slippage_bps"].items()}  # majors 0.0002, alts 0.0010


def side_cost(sym: str, k: float = 1.0) -> float:
    """Fee + slippage as a fraction of the leg's notional, one side."""
    return k * (FEE + SLIP["majors" if sym in MAJORS else "alts"])


# ── panel ───────────────────────────────────────────────────────────────────────────────────────────────────────────
def _daily(sym: str, end: pd.Timestamp) -> pd.DataFrame | None:
    f = CACHE / "perp_1h" / f"{sym}.parquet"
    d = pd.read_parquet(f)
    gf = OUT / "gapfill" / f"{sym}.parquet"              # whole days the monthly archive lacks (gapfill.py)
    if gf.exists():
        d = pd.concat([d, pd.read_parquet(gf)])
        d = d[~d.index.duplicated(keep="first")].sort_index()
    d = d[(d.index < end) & (d["quote_volume"] > 0)]  # guard first; zero-volume hours = not traded (crypto_perp_data.load)
    assert d.empty or d.index.max() < end
    if d.empty:
        return None
    g = d.groupby(d.index.floor("D"))
    out = pd.DataFrame({"open": g["open"].first(), "close": g["close"].last(), "qv": g["quote_volume"].sum(),
                        "hours": g["open"].size(),
                        "h0": pd.Series(d.index.hour, index=d.index).groupby(d.index.floor("D")).first() == 0})
    return out


def _funding_daily(sym: str, end: pd.Timestamp) -> pd.Series | None:
    """Sum of settled rates per holding day: a settlement at t belongs to the day whose (open, next open] holds t,
    so a position held from the open of day e to the open of day x pays the settlements in (open_e, open_x]."""
    # union of both caches, archive first (checked 2026-12-05: before 2024-07-01 funding/ adds no row and no differing
    # rate to funding_archive for the 418 perps in both; 47 perps are only in funding/)
    parts = [pd.read_parquet(f)["rate"] for sub in ("funding_archive", "funding")
             if (f := CACHE / sub / f"{sym}.parquet").exists()]
    if not parts:
        return None
    r = pd.concat(parts)
    r = r[r.index < end]
    assert r.empty or r.index.max() < end
    r = r[~r.index.duplicated(keep="first")]
    if r.empty:
        return None
    return r.groupby((r.index - pd.Timedelta("1ms")).floor("D")).sum()


def build_panel(end: pd.Timestamp = CUT, tag: str = "design") -> dict[str, pd.DataFrame]:
    f = OUT / f"panel_{tag}.parquet"
    if f.exists():
        p = pd.read_parquet(f)
        return {k: p[k] for k in p.columns.levels[0]}
    syms = json.loads((CACHE / "perp_coin_symbols.json").read_text())
    with ThreadPoolExecutor(8) as ex:
        dd = dict(zip(syms, ex.map(lambda s: _daily(s, end), syms)))
        ff = dict(zip(syms, ex.map(lambda s: _funding_daily(s, end), syms)))
    dd = {s: d for s, d in dd.items() if d is not None}
    p = {k: pd.DataFrame({s: d[k] for s, d in dd.items()}).sort_index() for k in ("open", "close", "qv", "hours", "h0")}
    idx = pd.date_range(p["close"].index[0], end - pd.Timedelta("1D"), freq="D")
    p = {k: v.reindex(idx) for k, v in p.items()}
    p["fund"] = pd.DataFrame({s: ff[s] for s in dd if ff.get(s) is not None}).reindex(index=idx, columns=list(dd))
    big = pd.concat(p, axis=1)
    big.to_parquet(f)
    return p


class Panel:
    """numpy views of the panel: rows = UTC days, columns = perps."""

    def __init__(self, end: pd.Timestamp = CUT, tag: str = "design"):
        p = build_panel(end, tag)
        self.days = p["close"].index
        self.syms = list(p["close"].columns)
        self.col = {s: i for i, s in enumerate(self.syms)}
        self.O = p["open"].to_numpy(float)
        self.C = p["close"].to_numpy(float)
        self.QV = p["qv"].fillna(0).to_numpy(float)
        self.F = p["fund"].to_numpy(float)                   # NaN = no settlement record that day
        self.has_fund = ~np.isnan(self.F).all(axis=0)
        self.Ff = np.nan_to_num(self.F)
        self.Cf = p["close"].ffill().to_numpy(float)         # valuation only (gaps / last price of a delisted perp)
        last = np.where(~np.isnan(self.C), np.arange(len(self.days))[:, None], -1).max(axis=0)
        self.last = last                                     # last day with a close, per perp
        self.N = len(self.days)
        self.cost = np.array([side_cost(s) for s in self.syms])

    def day(self, ts: str) -> int:
        return int(self.days.searchsorted(pd.Timestamp(ts, tz="UTC")))


# ── one trade: legs (perp column, signed weight in capital units at entry), entry fill day e, exit fill day x ─────────
def trade_pnl(P: Panel, legs: list[tuple[int, float]], e: int, x: int, k: float = 1.0, daily: np.ndarray | None = None):
    """Fills at the open of day e and the open of day x (x == P.N or a missing open: the last known close, flagged).
    Returns (gross, cost, funding, stale) in capital units; adds each day's mark-to-market net P&L into `daily`."""
    gross = cost = fund = 0.0
    stale = False
    for c, w in legs:
        pe = P.O[e, c]
        if x < P.N and np.isfinite(P.O[x, c]):
            px, xd = P.O[x, c], x
        else:                                               # delisted / halted / forced close at the end of the data
            lastday = min(x, P.N) - 1
            px, xd, stale = P.Cf[lastday, c], lastday, True
        q = w / pe
        g = q * (px - pe)
        ce = abs(w) * P.cost[c] * k
        cx = abs(q * px) * P.cost[c] * k
        days = np.arange(e, x)                              # funding days e..x-1 (settlements in (open_e, open_x])
        opens = np.where(np.isfinite(P.O[days, c]), P.O[days, c], P.Cf[np.maximum(days - 1, 0), c])
        f_each = -np.sign(w) * np.abs(q * opens) * P.Ff[days, c]   # + = received
        if k != 1.0:
            f_each = np.where(f_each < 0, k * f_each, f_each)
        f = float(f_each.sum())
        gross += g
        cost += ce + cx
        fund += f
        if daily is not None:
            path = P.Cf[e:xd + 1, c]                        # closes e..xd
            mtm = np.diff(path, prepend=pe)                 # day e: close - entry; then close-to-close
            if xd == x:                                     # exit at the open of x: day x moves from close x-1 to the fill
                mtm[-1] = px - P.Cf[x - 1, c]
            daily[e:xd + 1] += q * mtm
            daily[e] -= ce
            daily[xd] -= cx
            daily[days] += f_each
    return gross, cost, fund, stale


# ── metrics ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def sharpe(d: np.ndarray) -> float:
    s = d.std(ddof=1)
    return float(d.mean() / s * np.sqrt(365)) if s > 0 else 0.0


def max_dd(d: np.ndarray) -> float:
    eq = np.cumsum(d)
    return float((eq - np.maximum.accumulate(np.maximum(eq, 0))).min())


def summarize(T: pd.DataFrame, daily: np.ndarray, days: pd.DatetimeIndex, start: int, stop: int) -> dict:
    """T: one row per trade with gross/cost/fund/net (capital units) and g (trade gross, capital units)."""
    if T.empty:
        return {"trades": 0}
    r = T["net"] / T["g"]
    d = daily[start:stop]
    out = {"trades": int(len(T)), "entry_days": int(T["e"].nunique()), "win_rate": float((T["net"] > 0).mean()),
           "mean_net_bps": float(r.mean() * 1e4), "mean_gross_bps": float((T["gross"] / T["g"]).mean() * 1e4),
           "mean_cost_bps": float((T["cost"] / T["g"]).mean() * 1e4),
           "mean_fund_bps": float((T["fund"] / T["g"]).mean() * 1e4),
           # shares of the gross (pre-cost) P&L; None when the gross P&L is not positive (nothing to take a share of)
           "cost_share": float(T["cost"].sum() / T["gross"].sum()) if T["gross"].sum() > 0 else None,
           "fund_share": float(-T["fund"].sum() / T["gross"].sum()) if T["gross"].sum() > 0 else None,
           "t_by_day": None, "sharpe": sharpe(d), "max_dd_pct": max_dd(d) * 100, "total_pct": float(d.sum() * 100),
           "mean_hold_days": float((T["x"] - T["e"]).mean()), "stale_exits": int(T["stale"].sum())}
    byday = (T["net"] / T["g"]).groupby(T["e"]).mean()
    if len(byday) > 2 and byday.std(ddof=1) > 0:
        out["t_by_day"] = float(byday.mean() / byday.std(ddof=1) * np.sqrt(len(byday)))
    yrs = {}
    ty = days[T["e"].to_numpy()].year
    dy = days[start:stop].year
    for y in sorted(set(ty)):
        m = ty == y
        yrs[int(y)] = {"trades": int(m.sum()), "win_rate": float((T["net"][m] > 0).mean()),
                       "mean_net_bps": float(r[m].mean() * 1e4), "net_pct": float(T["net"][m].sum() * 100),
                       "sharpe": sharpe(d[dy == y])}
    out["by_year"] = yrs
    return out


# ── pass rules (fixed in the task brief before any run) ─────────────────────────────────────────────────────────────
def design_checks(r: dict) -> dict[str, bool]:
    a, b = r["1x"], r["2x"]
    yrs = [y for y, v in a.get("by_year", {}).items() if v["trades"]]
    return {"sharpe_1x_ge_1": a.get("sharpe", -9) >= 1.0,
            "mean_net_2x_gt_0": b.get("mean_net_bps", -1) > 0,
            "trades_ge_100": a.get("trades", 0) >= 100,
            "entry_days_ge_50": a.get("entry_days", 0) >= 50,
            "positive_years_ge_2": sum(a["by_year"][y]["net_pct"] > 0 for y in yrs) >= 2,
            "above_control_p95": r["control"]["real_pct_mean"] > 95}


def holdout_checks(r: dict) -> dict[str, bool]:
    a = r["1x"]
    return {"trades_ge_30": a.get("trades", 0) >= 30, "mean_net_1x_gt_0": a.get("mean_net_bps", -1) > 0,
            "sharpe_1x_ge_0.5": a.get("sharpe", -9) >= 0.5}
