"""Round 16 W3 (IDX): shared pieces for Part A, the near-miss replay (PREREG.md).

Reuses, unchanged: round 13 W1's engine patch (`w1_common.run_gated`, `base_signals`, the hourly loaders), round 14
W1's panel, regime pin and limit flags. Nothing here writes outside this folder.
"""
from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"
W1 = ROOT / "scripts/research/round14/w1_idx_bear"
R13 = ROOT / "scripts/research/idx_round13/w1_replay"
for p in (W1, R13):
    sys.path.insert(0, str(p))
import common as C  # noqa: E402  round 14 W1
import w1_common as w  # noqa: E402  round 13 W1 (patches engine.build_signals on import)
from edgewise.backtest import batch  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402

DAILY = ["idx-52w-high-hold-alt-v4", "idx-52w-high-hold-v10", "idx-calm-uptrend-v5", "idx-elliott-wave3-swing-v11",
         "idx-foreign-accumulation", "idx-near-high-squeeze-release-momentum", "idx-turtle-breakout-sweep",
         "idx-recovery-leaders"]
HOURLY = ["idx-intraday-gap-down-reversal-v3", "idx-intraday-opening-range-break-v3",
          "idx-intraday-prior-day-high-break-v3", "idx-intraday-vwap-reclaim-v3", "idx-intraday-abcd-reversal-v3",
          "idx-intraday-sweep-reclaim-v3", "idx-intraday-rsi2-snapback-v3", "idx-intraday-squeeze-release-v3"]
# strategy grade as scan.strategies("idx", kind) listed it on 2026-12-22 (A=0 .. D=3, none=9): the scan's row order
GRADE = {"idx-52w-high-hold-alt-v4": 0, "idx-52w-high-hold-v10": 0, "idx-calm-uptrend-v5": 2,
         "idx-elliott-wave3-swing-v11": 2, "idx-foreign-accumulation": 2, "idx-near-high-squeeze-release-momentum": 2,
         "idx-turtle-breakout-sweep": 2, "idx-recovery-leaders": 9,
         "idx-intraday-gap-down-reversal-v3": 2, "idx-intraday-opening-range-break-v3": 2,
         "idx-intraday-prior-day-high-break-v3": 2, "idx-intraday-vwap-reclaim-v3": 2,
         "idx-intraday-abcd-reversal-v3": 3, "idx-intraday-sweep-reclaim-v3": 3, "idx-intraday-rsi2-snapback-v3": 3,
         "idx-intraday-squeeze-release-v3": 3}
TRIGGER = {
    "idx-52w-high-hold-alt-v4": ["close > year_high"], "idx-52w-high-hold-v10": ["close > year_high"],
    "idx-recovery-leaders": ["close > year_high"], "idx-calm-uptrend-v5": ["crosses_above(close, ma20)"],
    "idx-elliott-wave3-swing-v11": ["bos_up(5)", "wave2"], "idx-foreign-accumulation": ["acc", "not prev(acc, 1)"],
    "idx-near-high-squeeze-release-momentum": ["released"], "idx-turtle-breakout-sweep": ["turtle"],
    "idx-intraday-abcd-reversal-v3": ["abcd('bull', 3)", "close > open"],
    "idx-intraday-gap-down-reversal-v3": ["hour('Asia/Jakarta') == 10", "gap_pct <= -1.5", "close > day_open"],
    "idx-intraday-opening-range-break-v3": ["hour('Asia/Jakarta') >= 10", "hour('Asia/Jakarta') <= 11", "close > or_high"],
    "idx-intraday-prior-day-high-break-v3": ["crosses_above(close, y_high)", "hour('Asia/Jakarta') >= 10"],
    "idx-intraday-rsi2-snapback-v3": ["rsi2 < 8", "hour('Asia/Jakarta') >= 10"],
    "idx-intraday-squeeze-release-v3": ["prev(sq, 1) > 0", "sq < 1", "close > bb_up"],
    "idx-intraday-sweep-reclaim-v3": ["low < y_low", "close > y_low"],
    "idx-intraday-vwap-reclaim-v3": ["hour('Asia/Jakarta') >= 10", "prev(close, 1) < prev(vw, 1)", "close > vw"],
}
LIQ_NAME = "Trades more than Rp 12 bn a day"
BANDS = [(0, 1e9, "<1bn"), (1e9, 5e9, "1-5bn"), (5e9, 12e9, "5-12bn"), (12e9, np.inf, ">=12bn")]
NAMES = {1.0: "bull", 0.0: "mixed", -1.0: "bear"}


def spec(stem: str):
    return load_spec(ROOT / "strategies" / f"{stem}.yaml")


def market_spec(s):
    """The same spec bought at the next open: `entry.stop` removed (the bot buys near-misses at market, D-193)."""
    ent = dict(s.raw.get("entry") or {})
    ent.pop("stop", None)
    return dataclasses.replace(s, raw={**s.raw, "entry": ent})


def conditions(stem: str, s) -> list[tuple[str, str, str]]:
    """(signal column, text, class) for every rule and confluence, class in GATE / TRIGGER / CONF."""
    trig = set(TRIGGER[stem])
    out = []
    for k, r in enumerate(s.long.rules):
        t = str(r)
        cls = "GATE" if ("regime(" in t or "breadth(" in t) else "TRIGGER" if t in trig else "CONF"
        out.append((f"long_rule::{k}", t, cls))
    for c in s.long.confluences:
        n = c["name"]
        cls = "GATE" if (n == LIQ_NAME or "breadth(" in str(c["when"]) or "regime(" in str(c["when"])) else "CONF"
        out.append((f"long_conf::{n}", n, cls))
    missing_trig = trig - {t for _, t, _ in out}
    assert not missing_trig, (stem, missing_trig)
    return out


def band(v: float) -> str:
    for lo, hi, name in BANDS:
        if lo <= v < hi:
            return name
    return "na"


def classify(miss_gate: np.ndarray, miss_trig: np.ndarray) -> np.ndarray:
    return np.where(miss_gate & miss_trig, "NGT", np.where(miss_gate, "NG", np.where(miss_trig, "NT", "NC")))


def bar_table(stem: str, s, sig: pd.DataFrame, universe: np.ndarray) -> dict[str, np.ndarray]:
    """Per bar: share, fired, valid plan, NM flag, missing gate / trigger / confluence counts, gate-only."""
    conds = conditions(stem, s)
    M = np.column_stack([sig[col].to_numpy(bool) for col, _, _ in conds])
    cls = np.array([c for _, _, c in conds])
    met = M.sum(1)
    share = met / M.shape[1]
    fired = sig["long_entry"].to_numpy(bool)
    close = sig["close"].to_numpy(float)
    dist = sig["stop_dist"].to_numpy(float)
    valid = np.isfinite(dist) & (dist > 0) & (close > 0) & (dist < close)
    miss = ~M
    mg = miss[:, cls == "GATE"].any(1) if (cls == "GATE").any() else np.zeros(len(sig), bool)
    mt = miss[:, cls == "TRIGGER"].any(1)
    mc = miss[:, cls == "CONF"].sum(1) if (cls == "CONF").any() else np.zeros(len(sig), int)
    gate_only = mg & ~mt & (mc == 0)
    nm = universe & valid & (share >= 0.7 - 1e-12) & ~fired
    return {"share": share, "fired": fired & universe, "valid": valid, "nm": nm, "mg": mg, "mt": mt, "mc": mc,
            "gate_only": gate_only, "miss_mask": miss, "names": [t for _, t, _ in conds]}


def fix_locked_exits(t: pd.DataFrame, df: pd.DataFrame, lock_dn: np.ndarray, ss, k: float) -> pd.DataFrame:
    """An exit on a bar locked at the lower limit is moved to the next unlocked open (round 15 W5's rule)."""
    if t.empty:
        return t
    opn = df["open"].to_numpy(float)
    gi = df.index.get_indexer(t["entry_time"])
    xi = df.index.get_indexer(t["exit_time"])
    cc = w.engine.Costs.from_spec(ss)
    cc = cc.scaled(k) if k != 1.0 else cc
    t = t.copy()
    t["exit_locked"] = False
    for ix, (row_i, x0) in enumerate(zip(t.index, xi, strict=True)):
        if not lock_dn[x0]:
            continue
        nxt = np.flatnonzero(~lock_dn[x0 + 1:])
        if not len(nxt):
            continue
        j = x0 + 1 + int(nxt[0])
        fill = opn[j] * (1 - cc.slip(opn[j]))
        q, e, stp = float(t.at[row_i, "qty"]), float(t.at[row_i, "entry"]), float(t.at[row_i, "stop"])
        pnl = q * (fill - e) - e * q * cc.buy_fee_pct / 100 - fill * q * cc.sell_fee_pct / 100
        t.at[row_i, "pnl"], t.at[row_i, "r"] = pnl, pnl / ((e - stp) * q)
        t.at[row_i, "pct"] = 100 * pnl / (e * q)
        t.at[row_i, "exit"], t.at[row_i, "exit_time"] = fill, df.index[j]
        t.at[row_i, "bars"] = j - gi[ix] + 1
        t.at[row_i, "exit_locked"] = True
    return t


def pf(r) -> float:
    r = np.asarray(r, float)
    g, l_ = r[r > 0].sum(), -r[r < 0].sum()
    return float(g / l_) if l_ > 0 else float("inf")


def stats(r: np.ndarray, day: np.ndarray | None = None) -> dict:
    r = np.asarray(r, float)
    if not len(r):
        return {"n": 0}
    win = float((r > 0).mean())
    aw = r[r > 0].mean() if (r > 0).any() else np.nan
    al = -r[r <= 0].mean() if (r <= 0).any() else np.nan
    be = float(al / (al + aw)) if np.isfinite(aw) and np.isfinite(al) and (al + aw) > 0 else np.nan
    out = {"n": int(len(r)), "mean": round(float(r.mean()), 3), "win": round(win, 3), "be_win": round(be, 3),
           "pf": round(pf(r), 2)}
    if day is not None:
        out["days"] = int(len(np.unique(day)))
    return out


def boot_p5(r: np.ndarray, day: np.ndarray, B: int = 5000, seed: int = 16) -> float:
    """Day-clustered bootstrap 5th percentile of the mean R."""
    r = np.asarray(r, float)
    if len(r) < 5:
        return float("nan")
    d = pd.Series(r).groupby(np.asarray(day)).agg(["sum", "count"])
    s, n = d["sum"].to_numpy(), d["count"].to_numpy()
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(B, len(d)))
    return float(np.percentile(s[idx].sum(1) / n[idx].sum(1), 5))


def idx_regimes() -> pd.DataFrame:
    d = pd.read_csv(ROOT / "scripts/research/round14/regimes_idx.csv", index_col=0, parse_dates=True)
    d.index = d.index.tz_convert(None).normalize()
    return d


def prime() -> None:
    """Pin regime("idx") to the shared label (round 15 W5's pin: the current regime.py keeps CLOSES in _MEMO; round
    14's prime_regime wrote labels and now fails its own probe). Checked against regimes_idx.csv on every session."""
    import time

    from edgewise.data import regime as rg
    d = idx_regimes()
    rg._MEMO["idx"] = (d["close"].astype(float), time.monotonic() + 1e9)
    mine = rg.table("idx")
    ref = d["regime"].map({"bull": 1.0, "mixed": 0.0, "bear": -1.0})
    both = mine.index.intersection(ref.index)
    bad = int((mine.reindex(both).fillna(9) != ref.reindex(both).fillna(9)).sum())
    assert bad == 0, f"pinned label differs on {bad} sessions"


def pin_series(lab: pd.Series) -> None:
    """Pin regime("idx") to a given session-dated label series (+1 / 0 / -1), for the Part B variants."""
    from edgewise.data import regime as rg
    rg.table = lambda market: lab


def account(e: np.ndarray, x: np.ndarray, sym: np.ndarray, pct: np.ndarray, stop_frac: np.ndarray,
            risk: np.ndarray, price: np.ndarray | None = None, eq0: float = 100_000_000.0) -> tuple[float, float, int]:
    """Demo account (config/risk.yaml: risk a trade as given, open risk <= 5%, position <= 20%, IDX bucket 60%, one
    position a stock). Trades in the given order (entry day e, exit day x as day numbers). With `price`, lots of 100.
    Returns (total %, max drawdown %, trades taken). shortcut: exits are booked at the exit day's start, no mark-to-
    market inside a trade, as round 14.5's book.account."""
    bal = peak = eq0
    dd = 0.0
    open_: list[tuple[int, float, float, float, str]] = []   # (exit, cost, risk, pct, sym)
    taken = 0

    def close_until(day: int, inclusive: bool) -> None:
        nonlocal bal, peak, dd
        keep = []
        for p in sorted(open_, key=lambda p: p[0]):
            if p[0] < day or (inclusive and p[0] == day):
                bal += p[1] * p[3] / 100
                peak = max(peak, bal)
                dd = min(dd, 100 * (bal / peak - 1))
            else:
                keep.append(p)
        open_[:] = keep

    for i in range(len(e)):
        close_until(int(e[i]), False)
        if any(p[4] == sym[i] for p in open_):
            continue
        sf = float(stop_frac[i])
        if not sf > 0:
            continue
        used = sum(p[1] for p in open_)
        room = 0.05 * bal - sum(p[2] for p in open_)
        val = min(float(risk[i]) * bal, room) / sf
        val = min(val, 0.20 * bal, 0.60 * bal - used)
        if price is not None:
            val = np.floor(max(val, 0) / (100 * price[i])) * 100 * price[i]
        if val <= 0:
            continue
        taken += 1
        open_.append((int(x[i]), val, val * sf, float(pct[i]), sym[i]))
    close_until(10**9, True)
    return 100 * (bal / eq0 - 1), dd, taken


def demo(t: pd.DataFrame, risk_col: str = "risk", draws: int = 200, seed: int = 16, lots: bool = True) -> dict:
    """Median (and 5th / 95th percentile) over `draws` random same-day orders of the demo account."""
    if t.empty:
        return {"ret": None}
    t = t.assign(e=(pd.to_datetime(t["entry_day"]) - pd.Timestamp("2000-01-01")).dt.days,
                 x=(pd.to_datetime(t["exit_day"]) - pd.Timestamp("2000-01-01")).dt.days)
    rng = np.random.default_rng(seed)
    rets, dds, ns = [], [], []
    for _ in range(draws):
        o = t.assign(_r=rng.random(len(t))).sort_values(["e", "_r"], kind="stable")
        r, d, n = account(o["e"].to_numpy(), o["x"].to_numpy(), o["sym"].to_numpy(), o["pct"].to_numpy(),
                          (o["stop_frac"]).to_numpy(), o[risk_col].to_numpy(),
                          o["entry"].to_numpy() if lots and "entry" in o else None)
        rets.append(r), dds.append(d), ns.append(n)
    return {"ret": round(float(np.median(rets)), 1), "ret_p5": round(float(np.percentile(rets, 5)), 1),
            "ret_p95": round(float(np.percentile(rets, 95)), 1), "dd": round(float(np.median(dds)), 1),
            "taken": int(np.median(ns))}
