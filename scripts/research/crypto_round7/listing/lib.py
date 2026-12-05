"""Crypto round 7, LISTING search: shared loader with the holdout guard.

Protocol: vault/30-Research/2026-12-04 Crypto strategies round 7, new sources.md (read only).

Holdout guard: every bar file is read with a parquet filter `time < 2024-07-01` (rows from the holdout never leave the
file) and the cut is asserted again. `crypto_pit_data.load`, the funding reader and the round-2 hooks (btc(), xrank()
peers, funding()) are re-pointed at the cut loaders BEFORE `crypto_round2` is used, and its output folder is moved to
this search's results folder. A coin whose first bar is on or after 2024-07-01 reads as `None`: its listing date is
never known to the search. Point-in-time lists are rebuilt from cut bars (months to 2024-06 only); the cached
pit_top*.json / perp_members_*.json files hold later months and are never read.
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
import crypto_perp_data as perp  # noqa: E402
import crypto_pit_data as pit  # noqa: E402

CUT = pd.Timestamp("2024-07-01", tz="UTC")           # holdout starts here: nothing at or after it is ever read
VAL_START = pd.Timestamp("2022-08-01", tz="UTC")
VAL_END = pd.Timestamp("2024-06-30", tz="UTC")       # last validation entry day (inclusive)
OUT = ROOT / "data" / "results" / "research" / "crypto_round7" / "listing"
OUT.mkdir(parents=True, exist_ok=True)
CACHE = pit.CACHE


def _read(path: Path) -> pd.DataFrame | None:
    if not path.exists():
        return None
    try:
        d = pd.read_parquet(path, filters=[("time", "<", CUT)])
    except Exception:  # some cached files name the index column __index_level_0__
        d = pd.read_parquet(path, filters=[("__index_level_0__", "<", CUT)])
    assert d.empty or d.index.max() < CUT, f"holdout leak {path}"
    return None if d.empty else d


def load(sym: str, tf: str = "1d") -> pd.DataFrame | None:
    """Spot bars of `sym` (every USDT pair incl. delisted), < CUT. None when no bar before the cut."""
    return _read(CACHE / f"spot_{tf}" / f"{sym}.parquet")


def load_perp(sym: str, tf: str = "1h") -> pd.DataFrame | None:
    """USDT-M perp candles that traded (quote volume > 0), < CUT."""
    d = _read(CACHE / f"perp_{tf}" / f"{sym}.parquet")
    return None if d is None else d[d["quote_volume"] > 0]


def funding(perp_sym: str) -> pd.Series | None:
    f = CACHE / "funding" / f"{perp_sym}.parquet"
    if not f.exists():
        f = CACHE / "funding_archive" / f"{perp_sym}.parquet"
    if not f.exists():
        return None
    d = pd.read_parquet(f)
    d = d[d.index < CUT]
    assert d.empty or d.index.max() < CUT
    return d["rate"] if len(d) else None


_PFIRST: dict[str, pd.Timestamp | None] = {}


def load_trimmed(sym: str, tf: str = "1d") -> pd.DataFrame | None:
    """Spot bars from the day of the coin's first perp candle on (what the live scan sees on `.P` candles); None when
    the coin never had a perp before the cut. Used for the coin's own bars only; BTC and peer context stay untrimmed."""
    d = load(sym, tf)
    if d is None:
        return None
    if not _PFIRST:
        L = pd.read_parquet(OUT / "listings.parquet")
        _PFIRST.update({r.sym: (None if pd.isna(r.perp_first) else r.perp_first.floor("D")) for r in L.itertuples()})
    pf = _PFIRST.get(sym)
    if pf is None:
        return None
    d = d[d.index >= pf]
    return None if d.empty else d


pit.load = load
_BTCF: dict[str, pd.DataFrame] = {}
_PEER: dict[tuple, pd.DataFrame | None] = {}


def _btc_bars(tf: str, start: str, end: str | None) -> pd.DataFrame:
    if tf not in _BTCF:
        b = load("BTCUSDT", tf)[["open", "high", "low", "close", "volume"]].copy()
        b.attrs["symbol"] = "BINANCE:BTCUSDT"
        _BTCF[tf] = b
    b = _BTCF[tf]
    b = b[b.index >= pd.Timestamp(start, tz="UTC")]
    if end:
        b = b[b.index < min(pd.Timestamp(end, tz="UTC"), CUT)]
    assert b.empty or b.index.max() < CUT
    return b


def _peer_bars(symbol: str, tf: str, start: str, end: str | None) -> pd.DataFrame | None:
    key = (symbol, tf)
    if key not in _PEER:
        b = load(symbol.split(":")[1], tf)
        _PEER[key] = None if b is None else b[["open", "high", "low", "close", "volume"]]
    b = _PEER[key]
    return None if b is None else (b[b.index < pd.Timestamp(end, tz="UTC")] if end else b)


def _funding_rates(symbol: str, start: str, end: str | None):
    p = pit.perp_of(symbol.split(":")[1], pit.perp_symbols())
    if p is None:
        return None
    r = funding(p)
    if r is None:
        return None
    return r[r.index < pd.Timestamp(end, tz="UTC")] if end else r


import crypto_round2 as r2  # noqa: E402  (after pit.load is patched)

assert r2.pit.load is load
r2.expr._btc_bars, r2.expr._peer_bars, r2.expr._funding_rates = _btc_bars, _peer_bars, _funding_rates
r2.OUT = OUT / "r2"
r2.RUNS, r2.LOOKS = r2.OUT / "runs.jsonl", r2.OUT / "looks.json"
r2.OUT.mkdir(parents=True, exist_ok=True)
r2.MIN_SEG = 8   # the engine harness drops listings under 50 bars, exactly the coins that die young; keep them here

# ── listings ────────────────────────────────────────────────────────────────────────────────────────────────────
_LIST: pd.DataFrame | None = None


def listings() -> pd.DataFrame:
    """One row per spot USDT pair that has a bar before the cut: first bar, last bar (cut), bars, delisted-by-cut flag,
    the perp symbol and its first candle (from the perp archive, cut). Coins first listed on or after the cut are absent."""
    global _LIST
    if _LIST is not None:
        return _LIST
    f = OUT / "listings.parquet"
    if f.exists():
        _LIST = pd.read_parquet(f)
        assert _LIST["first"].max() < CUT
        return _LIST
    perps = set(perp.symbols())
    rows = []
    for s in pit.symbols():
        d = load(s, "1d")
        if d is None or (s[:-4].endswith("B") and d.index[0] >= pit.TOKENIZED_FROM):
            continue
        p = pit.perp_of(s, perps)
        pf = None
        if p is not None:
            pd1 = load_perp(p, "1h")
            pf = None if pd1 is None else pd1.index[0]
        rows.append({"sym": s, "first": d.index[0], "last": d.index[-1], "bars": len(d), "perp": p, "perp_first": pf,
                     "gone": bool(d.index[-1] < CUT - pd.Timedelta("5D"))})
    _LIST = pd.DataFrame(rows)
    _LIST.to_parquet(f)
    return _LIST


# ── point-in-time lists from cut bars ──────────────────────────────────────────────────────────────────────────
_MEM: dict[int, dict[str, list[str]]] = {}


def members(top_n: int) -> dict[str, list[str]]:
    """pit.pit_members logic on cut bars, months 2017-09 .. 2024-06 (month M known at M's first 00:00 UTC)."""
    if top_n in _MEM:
        return _MEM[top_n]
    f = OUT / f"pit_top{top_n}_to202406.json"
    if f.exists():
        _MEM[top_n] = json.loads(f.read_text())
        return _MEM[top_n]
    qv, cl, vol = {}, {}, {}
    for s in pit.symbols():
        d = load(s, "1d")
        if d is None or (s[:-4].endswith("B") and d.index[0] >= pit.TOKENIZED_FROM):
            continue
        qv[s], cl[s], vol[s] = d["quote_volume"], d["close"], d["volume"]
    QV, CL, VOL = pd.DataFrame(qv), pd.DataFrame(cl), pd.DataFrame(vol)
    assert QV.index.max() < CUT
    out: dict[str, list[str]] = {}
    for m in pd.date_range(pd.Timestamp("2017-09-01", tz="UTC"), pd.Timestamp("2024-06-01", tz="UTC"), freq="MS"):
        win = QV.loc[(QV.index >= m - pd.Timedelta(days=pit.RANK_DAYS)) & (QV.index < m)]
        n_bars = CL.loc[CL.index < m].notna().sum()
        alive = (VOL.loc[(VOL.index >= m - pd.Timedelta(days=pit.ALIVE_DAYS)) & (VOL.index < m)] > 0).any()
        move = CL.loc[(CL.index >= m - pd.Timedelta(days=pit.RANK_DAYS)) & (CL.index < m)].pct_change(
            fill_method=None).abs().median()
        ok = (n_bars >= pit.MIN_DAYS) & alive & (move >= pit.PEG_MOVE)
        score = win.sum()[ok[ok].index]
        out[f"{m:%Y-%m}"] = list(score.sort_values(ascending=False).index[:top_n])
    f.write_text(json.dumps(out))
    _MEM[top_n] = out
    return out


r2._PEERS["members"] = {m: [f"BINANCE:{s}" for s in v] for m, v in members(40).items()}


def log(rec: dict, name: str = "versions.jsonl") -> None:
    with open(OUT / name, "a") as fh:
        fh.write(json.dumps(rec, default=str) + "\n")


def r_stats(r: np.ndarray) -> dict:
    r = np.asarray(r, float)
    if not len(r):
        return {"n": 0}
    w, lo = r[r > 0], r[r <= 0]
    aw, al = (w.mean() if len(w) else 0.0), (lo.mean() if len(lo) else 0.0)
    return {"n": int(len(r)), "avg_r": round(float(r.mean()), 4), "win": round(100 * len(w) / len(r), 1),
            "be_win": round(100 * -al / (aw - al), 1) if aw - al > 0 else None,
            "pf": round(float(w.sum() / -lo.sum()), 3) if lo.sum() < 0 else None}


def t_by_day(entry_time: pd.Series, r: np.ndarray) -> tuple[float, int]:
    """t-statistic of the mean of per-entry-day mean R (trades on one day count as one observation)."""
    g = pd.Series(np.asarray(r, float)).groupby(pd.DatetimeIndex(entry_time).normalize()).mean()
    if len(g) < 3 or g.std(ddof=1) == 0:
        return float("nan"), len(g)
    return float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))), int(len(g))


# ── harness-only DSL input: listing_age() ─────────────────────────────────────────────────────────────────────
_SEGSTART: dict[str, np.ndarray] = {}


def _seg_starts() -> dict[str, np.ndarray]:
    """Per symbol, the first spot bar (UTC day, int64 ns) of each listing segment (a gap over 2 days starts a new one)."""
    if not _SEGSTART:
        P = pd.read_parquet(OUT / "panel.parquet", columns=["sym", "seg", "age"])
        first = P[P["age"] == 0]
        for sym, g in first.groupby("sym"):
            _SEGSTART[sym] = np.sort(g.index.as_unit("ns").asi8)
    return _SEGSTART


def install_listing_age() -> None:
    """Add `listing_age()` to the DSL functions of THIS process: the days from the first spot bar of the coin's current
    listing segment to the bar's day (0 on the first bar). Live definition: days since the first Binance spot daily kline
    of the coin (`api/v3/klines?symbol=XUSDT&interval=1d&startTime=0&limit=1`), read once per coin."""
    orig = r2.expr.build_functions

    def build(df):
        f = orig(df)
        sym = str(df.attrs.get("symbol", "")).split(":")[-1]

        def listing_age():
            st = _seg_starts().get(sym)
            if st is None:
                return pd.Series(np.nan, index=df.index)
            t = df.index.floor("D").as_unit("ns").asi8
            k = np.searchsorted(st, t, side="right") - 1
            age = np.where(k >= 0, (t - st[np.clip(k, 0, None)]) / 86_400_000_000_000, np.nan)
            return pd.Series(age, index=df.index)
        f["listing_age"] = listing_age
        return f
    r2.expr.build_functions = build
