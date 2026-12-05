"""Crypto round 6, TREND search: shared harness.

Protocol: vault/30-Research/2026-12-04 Crypto strategies round 6, brute force.md (read only).

Holdout guard: every bar file is cut to < 2024-07-01 the moment it is read (crypto_pit_data.load is replaced here before
crypto_round2 is imported, so the engine's btc() and xrank() peers read the same cut bars), and the cut is asserted.
Point-in-time members are rebuilt from the cut bars for months up to 2024-06 only (the cached pit_top*.json files,
which hold later months, are never read).

Engine: the repo's `batch.stock_spec` + `engine.run` (swing mode: 126-day cap, soft exit from 105 days, crypto costs
with the coin's slippage tier and 0.01%/8h funding). Nothing of the engine is re-implemented. For speed the search
patches `engine.build_signals` with a cached frame built by the real `spec.build_signals` from DSL expressions
(`features.py`); every finalist is re-run from its YAML with nothing patched and must give the same trades.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "research"))

import crypto_pit_data as pit  # noqa: E402

HOLD = pd.Timestamp("2024-07-01", tz="UTC")       # holdout starts here: nothing at or after it is ever read
TRAIN_END = pd.Timestamp("2022-06-30", tz="UTC")  # last training entry day (cut earlier by the version's longest hold)
VAL_START = pd.Timestamp("2022-08-01", tz="UTC")
VAL_END = pd.Timestamp("2024-06-30", tz="UTC")    # last validation entry day (inclusive)
OUT = ROOT / "data" / "results" / "research" / "crypto_round6" / "trend"
OUT.mkdir(parents=True, exist_ok=True)

_orig_load = pit.load


def safe_load(sym: str, tf: str = "1d") -> pd.DataFrame | None:
    """pit.load cut to bars opening before 2024-07-01 (daily bar of 2024-06-30 is the last one)."""
    d = _orig_load(sym, tf)
    if d is None:
        return None
    d = d[d.index < HOLD]
    assert d.empty or d.index.max() < HOLD, f"holdout leak {sym} {tf}"
    return d


pit.load = safe_load
import crypto_round2 as r2  # noqa: E402  (patches expr._btc_bars / _peer_bars / _funding_rates with pit.load)

assert r2.pit.load is safe_load


def _funding_rates_cut(symbol: str, start: str, end: str | None) -> pd.Series | None:
    s = _orig_funding(symbol, start, end)
    if s is None:
        return None
    s = s[s.index < HOLD]
    assert s.empty or s.index.max() < HOLD
    return s


_orig_funding = r2._funding_rates
r2.expr._funding_rates = _funding_rates_cut


def members(top_n: int) -> dict[str, list[str]]:
    """Point-in-time top-N by 30-day quote volume, months 2017-09 .. 2024-06, rules of crypto_pit_data.pit_members,
    built from the cut bars. Month M uses bars that closed before M's first day."""
    f = OUT / f"pit_top{top_n}_to202406.json"
    if f.exists():
        return json.loads(f.read_text())
    qv, cl, vol = {}, {}, {}
    for s in pit.symbols():
        d = safe_load(s, "1d")
        if d is None or d.empty or (s[:-4].endswith("B") and d.index[0] >= pit.TOKENIZED_FROM):
            continue
        qv[s], cl[s], vol[s] = d["quote_volume"], d["close"], d["volume"]
    QV, CL, VOL = pd.DataFrame(qv), pd.DataFrame(cl), pd.DataFrame(vol)
    assert QV.index.max() < HOLD
    out: dict[str, list[str]] = {}
    for m in pd.date_range(pd.Timestamp("2017-09-01", tz="UTC"), pd.Timestamp("2024-06-01", tz="UTC"), freq="MS"):
        win = QV.loc[(QV.index >= m - pd.Timedelta(days=pit.RANK_DAYS)) & (QV.index < m)]
        hist = CL.loc[CL.index < m]
        n_bars = hist.notna().sum()
        alive = (VOL.loc[(VOL.index >= m - pd.Timedelta(days=pit.ALIVE_DAYS)) & (VOL.index < m)] > 0).any()
        move = CL.loc[(CL.index >= m - pd.Timedelta(days=pit.RANK_DAYS)) & (CL.index < m)].pct_change(
            fill_method=None).abs().median()
        ok = (n_bars >= pit.MIN_DAYS) & alive & (move >= pit.PEG_MOVE)
        score = win.sum()[ok[ok].index]
        out[f"{m:%Y-%m}"] = list(score.sort_values(ascending=False).index[:top_n])
    f.write_text(json.dumps(out))
    return out


def ever(mem: dict[str, list[str]]) -> list[str]:
    return sorted({s for v in mem.values() for s in v})


def member_mask(t: pd.DataFrame, mem: dict[str, list[str]]) -> pd.Series:
    return r2.member_mask(t, mem)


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


def t_by_day(t: pd.DataFrame) -> tuple[float, int]:
    """t-statistic of the mean of per-entry-day mean R (trades on one day count as one observation)."""
    g = t.groupby(t["entry_time"].dt.normalize())["r"].mean()
    if len(g) < 3 or g.std(ddof=1) == 0:
        return float("nan"), len(g)
    return float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))), int(len(g))


# xrank() peers: this search's own point-in-time top 40 (months to 2024-06), never the shared cache file
r2._PEERS["members"] = {m: [f"BINANCE:{s}" for s in v] for m, v in members(40).items()}
