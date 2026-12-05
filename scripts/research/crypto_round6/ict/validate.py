"""ICT search, round 6: validation (entries 2022-08-01 .. 2024-06-30) of training survivors, and the finalist checks.

Nothing here reads a bar from 2024-07-01 on (data.py cuts every frame). Validation only picks survivors; versions are never
changed after seeing it, except by the checks' own one-step neighbours (reported, never used to pick).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402
import data as D  # noqa: E402
import search as S  # noqa: E402
import versions as V  # noqa: E402

VLO, VHI = D.VAL_START, D.HOLD          # entries 2022-08-01 .. 2024-06-30 (frames end 2024-06-30 23:00)


def break_even(r: np.ndarray) -> float | None:
    w, l = r[r > 0], r[r <= 0]
    if len(w) == 0 or len(l) == 0:
        return None
    return float(abs(l.mean()) / (w.mean() + abs(l.mean())))


def summarize(t1: pd.DataFrame, t2: pd.DataFrame) -> dict:
    if t1.empty:
        return {"n": 0}
    r = t1["r"].to_numpy()
    tday, nd = core.day_t(t1)
    yr = t1["entry_time"].dt.year
    years = (VHI - VLO).days / 365.25
    w, l = r[r > 0].sum(), -r[r < 0].sum()
    coin = t1.groupby("symbol")["r"].sum().sort_values(ascending=False)
    month = t1.groupby(t1["entry_time"].dt.strftime("%Y-%m"))["r"].sum().sort_values(ascending=False)
    keep_c = t1[~t1["symbol"].isin(coin.index[:3])]
    keep_m = t1[~t1["entry_time"].dt.strftime("%Y-%m").isin(month.index[:3])]
    return {"n": int(len(r)), "days": nd, "per_year": round(len(r) / years, 1), "win": round(float((r > 0).mean()), 4),
            "be_win": round(break_even(r) or float("nan"), 4), "mean_r": round(float(r.mean()), 4),
            "mean_r_2x": round(float(t2["r"].mean()), 4) if not t2.empty else None,
            "pf": round(float(w / l), 3) if l > 0 else None, "t_day": round(tday, 2), "t_cl": round(core.cluster_t(t1), 2),
            "yr": {int(y): [int((yr == y).sum()), round(float(r[(yr == y).to_numpy()].mean()), 4)] for y in sorted(yr.unique())},
            "no_best3_coins": round(float(keep_c["r"].mean()), 4) if len(keep_c) else None,
            "no_best3_months": round(float(keep_m["r"].mean()), 4) if len(keep_m) else None,
            "coins": int(t1["symbol"].nunique()), "eod": int((t1["reason"] == "end_of_data").sum()),
            "stop_pct": round(100 * float(np.median(np.abs(t1["entry"] - t1["stop"]) / t1["entry"])), 3)}


def val_trades(v: dict, universe: dict[str, set[str]], x2: bool = False) -> pd.DataFrame:
    return V.trades(v, universe, VLO, VHI, x2=x2)


def quick(v: dict, universe=None) -> dict:
    u = universe or D.universe(v.get("u", "top10"))
    t1, t2 = val_trades(v, u), val_trades(v, u, True)
    return summarize(t1, t2)


# ── random draws ─────────────────────────────────────────────────────────────────────────────────────────────
def _entries_from(v: dict, universe: dict[str, set[str]], picks: dict[str, list[tuple[int, str]]]) -> pd.DataFrame:
    """Engine trades for chosen (signal bar, side) per coin, same stop rule and exits as the version."""
    ex = core.exit_dict(v["rr"], v["tstop"], v.get("manage"))
    out = []
    for sym, lst in picks.items():
        F, _ = V.frame(sym, v["tf"])
        n = len(F)
        le, se = np.zeros(n, bool), np.zeros(n, bool)
        for i, side in lst:
            (le if side == "long" else se)[i] = True
        sdl, sds = V.stop_dist(F, v, "long"), V.stop_dist(F, v, "short")
        t = core.run_trades(sym, v["tf"], F, le, se, np.where(np.isfinite(sdl), sdl, 0.0), np.where(np.isfinite(sds), sds, 0.0), ex,
                            risk_pct=v.get("risk", 0.5))
        if not t.empty:
            out.append(t)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def random_checks(v: dict, universe: dict[str, set[str]], actual: pd.DataFrame, draws: int = 200, seed: int = 7) -> dict:
    """Two checks with the version's own exits. any-day: each real trade moves to a random bar of the same coin inside the
    version's market filter (its hard filters) and the validation window; same-day: each real trade moves to a random other
    eligible coin (point-in-time top 10 that month) at the same signal-bar stamp. Share of draws whose mean R the real
    result beats (both checks run the engine on the moved entries, 1x costs)."""
    rng = np.random.default_rng(seed)
    tf = v["tf"]
    step = pd.Timedelta(tf)
    real = actual[~actual["x2"]] if "x2" in actual else actual
    info: dict[str, dict] = {}
    for sym, months in universe.items():
        fr = V.frame(sym, tf)
        if fr is None:
            continue
        F, mc = fr
        base = (F.index >= VLO) & (F.index < VHI) & np.isin(mc, V.mcodes(months))
        d = {"ix": F.index}
        for side in ("long", "short"):
            ok = base.copy()
            for a in v.get("filters") or []:   # the rule's market filter = its hard filters
                ok &= V.atom(F, a if side == "long" else V.mirror_atom(a))
            sd = V.stop_dist(F, v, side)
            good = np.isfinite(sd) & (sd > 0)
            d[side] = np.flatnonzero(ok & good)          # any-day pool
            d[side + "_stamp"] = base & good             # same-day eligibility (member that month, finite stop)
        info[sym] = d
    trades = [(r.symbol, r.entry_time - step, r.side) for r in real.itertuples()]
    cand = []
    for sym, sig_t, side in trades:                       # same-day candidates per real trade, fixed across draws
        c = []
        for s2, d2 in info.items():
            if s2 == sym:
                continue
            j = d2["ix"].searchsorted(sig_t)
            if j < len(d2["ix"]) and d2["ix"][j] == sig_t and d2[side + "_stamp"][j]:
                c.append((s2, int(j)))
        cand.append(c)
    res = {"any": [], "same": []}
    for _ in range(draws):
        a_picks: dict[str, list] = {}
        s_picks: dict[str, list] = {}
        for (sym, _t, side), c in zip(trades, cand, strict=True):
            pool = info[sym][side] if sym in info else []
            if len(pool):
                a_picks.setdefault(sym, []).append((int(rng.choice(pool)), side))
            if c:
                s2, j = c[int(rng.integers(len(c)))]
                s_picks.setdefault(s2, []).append((j, side))
        for key, picks in (("any", a_picks), ("same", s_picks)):
            t = _entries_from(v, universe, picks)
            res[key].append(float(t["r"].mean()) if not t.empty else float("nan"))
    am = float(real["r"].mean())
    out = {"actual_mean_r": round(am, 4), "trades_with_same_day_candidates": int(sum(1 for c in cand if c)), "trades": len(cand)}
    for k, x in res.items():
        x = np.array([y for y in x if np.isfinite(y)])
        out[k] = {"beats": round(float((x < am).mean()), 3) if len(x) else None,
                  "draw_mean": round(float(x.mean()), 4) if len(x) else None, "draws": int(len(x))}
    return out


def nearby(v: dict, universe: dict[str, set[str]] | None = None) -> list[dict]:
    """One-step moves of every numeric parameter (not the exit plan, not dropping a filter), each on validation at 1x."""
    u = universe or D.universe(v.get("u", "top10"))
    out = []
    base_manage = v.get("manage_name")
    for w in S.neighbours(v):
        if w.get("manage_name") != base_manage or len(w.get("filters") or []) != len(v.get("filters") or []):
            continue
        t = val_trades(w, u)
        out.append({"id": S.vid(w), "n": int(len(t)), "mean_r": round(float(t["r"].mean()), 4) if len(t) else None,
                    "diff": {k: w[k] for k in w if w[k] != v.get(k)}})
    return out


if __name__ == "__main__":
    print("import me")
