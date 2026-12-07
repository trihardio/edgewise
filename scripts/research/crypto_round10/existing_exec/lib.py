"""Crypto round 10, family `existing_exec`: shared loaders, hooks, funding, stats and controls (DESIGN side).

Holdout guard: every bar and funding file is read with a parquet filter `time < CUT` and asserted again. The DSL hooks
that would call Binance (btc() bars, listing_age() spot start) are re-pointed at these cut loaders on import.
Bars: Binance USDT-M perp 1h candles that traded (quote volume > 0), plus round 9's gap-fill days where they exist,
aggregated to 4h / 1d (a bar is kept when at least one hour traded). Costs: perp taker 0.05% a side, slippage 2 bps
BTC/ETH and 10 bps others (engine, via the `.P` symbol), engine funding set to ~0 and REAL funding added per trade
afterwards (sign kept: a long pays a positive rate, a short receives it; no funding file = 0.01% per 8 h against).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
RESEARCH = ROOT / "scripts" / "research"
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(RESEARCH))

from edgewise.backtest import batch, engine  # noqa: E402
from edgewise.strategies import expr  # noqa: E402

CUT = pd.Timestamp("2024-07-01", tz="UTC")
TRAIN_END = pd.Timestamp("2022-07-01", tz="UTC")      # train = entries before this (to 2022-06-30)
VAL_START = pd.Timestamp("2022-08-01", tz="UTC")      # validation = entries 2022-08-01 .. 2024-06-30
CACHE = ROOT / "data" / "cache" / "binance_vision"
GAPFILL = ROOT / "data" / "results" / "research" / "round9" / "crypto-statarb" / "gapfill"
OUT = ROOT / "data" / "results" / "research" / "crypto_round10" / "existing_exec"
OUT.mkdir(parents=True, exist_ok=True)
GAP = {"1d": pd.Timedelta("2D"), "4h": pd.Timedelta("1D"), "1h": pd.Timedelta("1D")}  # = crypto_round2.GAP
TINY_FUND = 1e-12   # engine refuses a perp with 0 funding; real funding is added per trade instead


def _read(path: Path, col: str = "time") -> pd.DataFrame | None:
    if not path.exists():
        return None
    try:
        d = pd.read_parquet(path, filters=[(col, "<", CUT)])
    except Exception:  # some cached files name the index column __index_level_0__ (round 7 lib note)
        d = pd.read_parquet(path, filters=[("__index_level_0__", "<", CUT)])
    assert d.empty or d.index.max() < CUT, f"holdout leak {path}"
    return None if d.empty else d


def perp_1h(sym: str) -> pd.DataFrame | None:
    d = _read(CACHE / "perp_1h" / f"{sym}.parquet")
    g = _read(GAPFILL / f"{sym}.parquet")
    if d is None:
        return None
    if g is not None:  # whole days the monthly archive lacks (2022-02-26..28, 2022-04-01..02), from daily files
        d = pd.concat([d, g[~g.index.isin(d.index)]]).sort_index()
    d = d[d["quote_volume"] > 0]
    assert d.index.max() < CUT
    return None if d.empty else d


def bars(sym: str, tf: str) -> pd.DataFrame | None:
    d = perp_1h(sym)
    if d is None or tf == "1h":
        return None if d is None else d[["open", "high", "low", "close", "volume"]]
    how = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}
    out = d[["open", "high", "low", "close", "volume"]].resample(tf, label="left", closed="left").agg(how)
    out = out[d["close"].resample(tf, label="left", closed="left").count() > 0]
    assert out.index.max() + pd.Timedelta(tf) <= CUT  # every bar closed before the cut
    return out


def spot(sym: str, tf: str) -> pd.DataFrame | None:
    return _read(CACHE / f"spot_{tf}" / f"{sym}.parquet")


_FUND: dict[str, pd.Series | None] = {}


def funding(sym: str) -> pd.Series | None:
    if sym not in _FUND:
        r = None
        for d in ("funding", "funding_archive"):
            f = _read(CACHE / d / f"{sym}.parquet", "t")
            if f is not None:
                r = f["rate"].sort_index()
                break
        _FUND[sym] = r
    return _FUND[sym]


# ── DSL hooks (cut data, no network) ────────────────────────────────────────────────────────────────────────
_BTC: dict[str, pd.DataFrame] = {}


def _btc_bars(tf: str, start: str, end: str | None) -> pd.DataFrame:
    """Binance SPOT BTCUSDT bars like the live hook, cut."""
    if tf not in _BTC:
        b = spot("BTCUSDT", tf)[["open", "high", "low", "close", "volume"]].copy()
        b.attrs["symbol"] = "BINANCE:BTCUSDT"
        _BTC[tf] = b
    b = _BTC[tf]
    b = b[b.index >= pd.Timestamp(start, tz="UTC")]
    if end:
        b = b[b.index < pd.Timestamp(end, tz="UTC")]
    assert b.empty or b.index.max() < CUT
    return b


_FIRST: dict[str, np.ndarray | None] = {}


def _spot_start(symbol: str) -> np.ndarray | None:
    """Live rule (expr._spot_start): the day of the first daily bar of the coin's spot USDT pair, from cut files."""
    base = symbol.partition(":")[2].removesuffix(".P").removesuffix("USDT")
    for prefix in ("1000000", "1000", "1M"):
        if base.startswith(prefix) and len(base) > len(prefix):
            base = base.removeprefix(prefix)
            break
    pair = f"{base}USDT"
    if pair not in _FIRST:
        d = spot(pair, "1d")
        _FIRST[pair] = None if d is None else np.asarray([d.index[0].tz_localize(None)], dtype="datetime64[ns]")
    return _FIRST[pair]


def _refuse(*_a, **_k):
    raise RuntimeError("network hook not allowed in the design harness")


expr._btc_bars, expr._spot_start = _btc_bars, _spot_start
expr._peer_bars = expr._peer_set = expr._funding_rates = expr._premium_closes = _refuse


# ── universe ────────────────────────────────────────────────────────────────────────────────────────────────
def members(top_n: int) -> dict[str, list[str]]:
    """Cached perp point-in-time lists (month M ranked on the 30 days before M), months before the cut only."""
    m = json.loads((CACHE / f"perp_members_{top_n}.json").read_text())
    return {k: v for k, v in m.items() if k < f"{CUT:%Y-%m}"}


def all_perps_before_cut() -> list[str]:
    out = []
    for f in sorted((CACHE / "perp_1h").glob("*.parquet")):
        d = _read(f)
        if d is not None and (d["quote_volume"] > 0).any():
            out.append(f.stem)
    return out


def segments(df: pd.DataFrame, tf: str, min_seg: int) -> list[pd.DataFrame]:
    """crypto_round2.segments: a halt longer than GAP starts another listing (token swaps, relistings)."""
    cut = [0, *np.flatnonzero(pd.Series(df.index).diff().gt(GAP[tf]).to_numpy()), len(df)]
    return [df.iloc[a:b] for a, b in zip(cut[:-1], cut[1:]) if b - a >= min_seg]


def costs(symbol: str) -> engine.Costs:
    fee = 0.05
    slip = 2.0 if batch.crypto_tier(symbol) == "majors" else 10.0
    return engine.Costs(fee, fee, slip, 0.0, TINY_FUND)


# ── real funding per trade ──────────────────────────────────────────────────────────────────────────────────
def funding_r(t: pd.DataFrame, sym: str, df: pd.DataFrame, partials: list[dict]) -> np.ndarray:
    """Per trade, real funding in R: settlements in (entry_time, exit_time] on the open fraction of the position
    (a partial at +k R reduces it from the open of the first bar whose high (long) / low (short) reached the level).
    Charged on entry notional like the engine. No funding file: 0.01% per 8 h against the position."""
    if t.empty:
        return np.array([])
    rate = funding(sym)
    rt, rv = (rate.index.as_unit("ns").asi8, rate.to_numpy(float)) if rate is not None else (None, None)
    idx = df.index.as_unit("ns").asi8
    hi, lo = df["high"].to_numpy(float), df["low"].to_numpy(float)
    lv = sorted(partials, key=lambda x: float(x["at_r"]))
    out = np.empty(len(t))
    for n, x in enumerate(t.itertuples()):
        d = 1 if x.side == "long" else -1
        dist = abs(x.entry - x.stop)
        e0, e1 = pd.Timestamp(x.entry_time).as_unit("ns").value, pd.Timestamp(x.exit_time).as_unit("ns").value
        cuts, frac = [e0], [1.0]
        left = 1.0
        if x.partials and lv:
            i0, i1 = np.searchsorted(idx, e0), np.searchsorted(idx, e1, side="right")
            for p in lv[: int(x.partials)]:
                level = x.entry + d * float(p["at_r"]) * dist
                hit = np.flatnonzero((hi[i0:i1] >= level) if d == 1 else (lo[i0:i1] <= level))
                if not len(hit):
                    break
                left = max(left - float(p["pct"]) / 100, 0.0)
                cuts.append(int(idx[i0 + hit[0]]))
                frac.append(left)
        if rt is None:
            hours = (e1 - e0) / 3.6e12
            out[n] = -0.0001 * hours / 8 * x.entry / dist
            continue
        k = (rt > e0) & (rt <= e1)
        ts, rs = rt[k], rv[k]
        f = np.asarray(frac)[np.searchsorted(np.asarray(cuts), ts, side="right") - 1] if len(ts) else np.array([])
        out[n] = -d * float((rs * f).sum()) * x.entry / dist
    return out


# ── statistics ──────────────────────────────────────────────────────────────────────────────────────────────
def t_by_day(t: pd.DataFrame, col: str = "R") -> tuple[float, int]:
    g = t.groupby(t["entry_time"].dt.normalize())[col].mean()
    if len(g) < 3 or g.std(ddof=1) == 0:
        return float("nan"), len(g)
    return float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))), int(len(g))


def demo(t: pd.DataFrame, risk_pct: float = 1.0, equity0: float = 100_000.0) -> dict:
    """1% of current (realised) equity at risk per trade, entries in time order, no portfolio caps (paper rule D-108)."""
    if t.empty:
        return {"final_pct": 0.0, "max_dd_pct": 0.0, "worst_month_pct": 0.0}
    ev = []
    for i, x in enumerate(t.itertuples()):
        a, b = pd.Timestamp(x.entry_time), pd.Timestamp(x.exit_time)
        ev.append((a, 1, i, x.R))                   # rank 1: entries
        ev.append((b, 0 if b > a else 2, i, x.R))  # exits of older trades before entries; a same-bar exit after its entry
    ev.sort(key=lambda e: (e[0], e[1], e[2]))
    eq, risk, curve = equity0, {}, []
    for ts, kind, i, r in ev:
        if kind == 1:
            risk[i] = eq * risk_pct / 100
        else:
            eq += risk.pop(i) * r
            curve.append((ts, eq))
    c = pd.Series([v for _, v in curve], index=pd.DatetimeIndex([k for k, _ in curve]))
    dd = float((c / c.cummax().clip(lower=equity0) - 1).min() * 100)
    me = c.groupby(c.index.to_period("M")).last()
    mret = me.pct_change()
    mret.iloc[0] = me.iloc[0] / equity0 - 1
    return {"final_pct": round((eq / equity0 - 1) * 100, 1), "max_dd_pct": round(dd, 1),
            "worst_month_pct": round(float(mret.min() * 100), 1)}


def stats(t: pd.DataFrame, years: float) -> dict:
    """The protocol list for one set of 1x trades (column R = engine R + real funding; R2 = the 2x-cost twin)."""
    if t.empty:
        return {"trades": 0}
    r = t["R"].to_numpy(float)
    w, lo = r[r > 0], r[r <= 0]
    aw, al = (w.mean() if len(w) else 0.0), (lo.mean() if len(lo) else 0.0)
    tt, days = t_by_day(t)
    yr = t.groupby(t["entry_time"].dt.year)["R"].agg(["count", "mean"]).round(3)
    side = t.groupby("side")["R"].agg(["count", "mean"]).round(3)
    best_coins = t.groupby("symbol")["R"].sum().sort_values(ascending=False)
    k5 = max(1, int(np.ceil(0.05 * len(best_coins))))
    best_days = t.groupby(t["entry_time"].dt.normalize())["R"].sum().sort_values(ascending=False)
    wins_pct = (t["side"].map({"long": 1, "short": -1}) * (t["exit"] / t["entry"] - 1) * 100)[t["R"] > 0]
    return {
        "trades": int(len(t)), "entry_days": days, "coins": int(t["symbol"].nunique()),
        "win_pct": round(100 * len(w) / len(r), 1),
        "be_win_pct": round(100 * -al / (aw - al), 1) if aw - al > 0 else None,
        "avg_r": round(float(r.mean()), 4), "avg_r_2x": round(float(t["R2"].mean()), 4),
        "pf": round(float(w.sum() / -lo.sum()), 3) if lo.sum() < 0 else None,
        "t_day": round(tt, 2), "per_year": round(len(t) / years, 1),
        "median_hold_bars": float(t["bars"].median()),
        "avg_win_pct_price": round(float(wins_pct.mean()), 2) if len(wins_pct) else None,
        "by_year": {int(k): [int(v["count"]), float(v["mean"])] for k, v in yr.iterrows()},
        "by_side": {k: [int(v["count"]), float(v["mean"])] for k, v in side.iterrows()},
        "without_best_5pct_coins": round(float(t[~t["symbol"].isin(best_coins.index[:k5])]["R"].mean()), 4),
        "without_best_5_days": round(float(t[~t["entry_time"].dt.normalize().isin(best_days.index[:5])]["R"].mean()), 4),
        "funding_r_mean": round(float(t["fund_r"].mean()), 4),
        "demo": demo(t),
    }


def random_checks(sig: pd.DataFrame, base: pd.DataFrame, n: int = 200, seed: int = 7) -> dict:
    """crypto_round6/holdout.py random_checks on R with real funding: `base` = every-day trades (same exits, same entry
    mode) of the same universe; any day = a random base trade of the same coin; same day = a random base trade of
    another coin entered the same UTC day."""
    rng = np.random.default_rng(seed)
    base = base.assign(day=base["entry_time"].dt.normalize())
    coin = {c: g["R"].to_numpy() for c, g in base.groupby("symbol")}
    day = {d: g for d, g in base.groupby("day")}
    days = sig["entry_time"].dt.normalize()
    pools = [(day[d][day[d]["symbol"] != c]["R"].to_numpy() if d in day else np.array([]))
             for c, d in zip(sig["symbol"], days)]
    cover = sum(len(p) > 0 for p in pools)
    anyd, same = [], []
    for _ in range(n):
        anyd.append(np.mean([rng.choice(coin[c]) for c in sig["symbol"] if c in coin and len(coin[c])]))
        same.append(np.mean([rng.choice(p) for p in pools if len(p)]))
    a = float(sig["R"].mean())
    return {"actual": round(a, 4),
            "any_day": {"mean": round(float(np.mean(anyd)), 4), "beats": round(float(np.mean(np.array(anyd) < a)), 3)},
            "same_day": {"mean": round(float(np.mean(same)), 4), "beats": round(float(np.mean(np.array(same) < a)), 3),
                         "covered": f"{cover}/{len(sig)}"}}
