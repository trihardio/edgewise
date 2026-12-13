"""W4 round 15 analysis: load engine trades, R with funding, cell statistics, controls, bootstrap, demo account."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import h  # noqa: E402

OUT = h.OUT
BLOCK_OF = lambda hr: (np.asarray(hr) // 6).astype(int)  # noqa: E731


def load(fam: str, tag: str, version: str | None = None) -> pd.DataFrame:
    d = pd.read_parquet(OUT / f"trades-{fam}-{tag}.parquet")
    if version:
        d = d[d["version"] == version]
    d["entry_time"] = pd.to_datetime(d["entry_time"], utc=True)
    d["exit_time"] = pd.to_datetime(d["exit_time"], utc=True)
    return d


def r_cols(d: pd.DataFrame, intraday: bool) -> tuple[pd.DataFrame, dict[tuple, pd.DataFrame]]:
    """(main trades of both cost runs in one frame: x2 False = 1x, True = 2x, column R = r + funding with the 2x funding
    convention on the 2x rows; {(ctrl, seed): control trades, 1x})."""
    f = d["fund_r"].fillna(0.0)
    r = d["r"] + np.where(d["x2"], np.where(f < 0, 2 * f, f), f)
    d = d.assign(R=r)
    m = d[(d["ctrl"] == "main")].copy()
    m["split"] = h.split_of(m["entry_time"], intraday)
    m["year"] = m["entry_time"].dt.year
    m["day"] = m["entry_time"].dt.floor("D")
    ctr = {}
    for (k, s), g in d[(d["ctrl"] != "main")].groupby(["ctrl", "seed"]):
        ctr[(k, int(s))] = g.assign(split=h.split_of(g["entry_time"], intraday), year=g["entry_time"].dt.year)
    return m, ctr


def boot5(t: pd.DataFrame, n: int = 2000, seed: int = 7, col: str = "R") -> tuple[float, float]:
    """Day-clustered bootstrap of the mean R: resample entry days with replacement. (5th, 95th) percentile."""
    if len(t) < 2:
        return (np.nan, np.nan)
    g = t.groupby("day")[col].agg(["sum", "count"])
    s, c = g["sum"].to_numpy(), g["count"].to_numpy()
    rng = np.random.default_rng(seed)
    k = len(s)
    ix = rng.integers(0, k, (n, k))
    m = s[ix].sum(1) / c[ix].sum(1)
    return float(np.percentile(m, 5)), float(np.percentile(m, 95))


def cell(t: pd.DataFrame, years: float | None = None, boot: bool = True) -> dict:
    """Statistics of the 1x rows of `t`; mean2 = mean R of the 2x-cost run's own trades in the same selection."""
    t2 = t[t["x2"]] if "x2" in t else t.iloc[0:0]
    t = t[~t["x2"]] if "x2" in t else t
    if t.empty:
        return {"n": 0}
    r = t["R"].to_numpy(float)
    w, lo = r[r > 0], r[r <= 0]
    aw, al = (w.mean() if len(w) else 0.0), (lo.mean() if len(lo) else 0.0)
    out = {"n": int(len(t)), "days": int(t["day"].nunique()), "win": round(100 * len(w) / len(r), 1),
           "be": round(100 * -al / (aw - al), 1) if aw - al > 0 else None, "mean": round(float(r.mean()), 4),
           "mean2": round(float(t2["R"].mean()), 4) if len(t2) else None,
           "pf": round(float(w.sum() / -lo.sum()), 3) if lo.sum() < 0 else None}
    if boot:
        out["b5"] = round(boot5(t)[0], 4)
    bc = t.groupby("symbol")["R"].sum().sort_values(ascending=False)
    bd = t.groupby("day")["R"].sum().sort_values(ascending=False)
    keep = t[~t["symbol"].isin(bc.index[:3]) & ~t["day"].isin(bd.index[:10])]
    out["ex3c10d"] = round(float(keep["R"].mean()), 4) if len(keep) else None
    if years:
        out["per_year"] = round(len(t) / years, 1)
    return out


def fmt(c: dict) -> str:
    if not c.get("n"):
        return "0 trades"
    m2 = "n/a" if c.get("mean2") is None else f"{c['mean2']:+.3f}"
    return (f"{c['n']} tr, {c['win']}%/{c['be']}% win/BE, {c['mean']:+.3f}R (2x {m2}), PF {c['pf']}"
            + (f", b5 {c['b5']:+.3f}" if "b5" in c else ""))


def ctrl_means(ctr: dict, split: str | None, side: str | None = None) -> dict:
    out = {}
    for kind in ("rand", "shift"):
        ms = []
        for (k, s), g in ctr.items():
            if k != kind:
                continue
            if split:
                g = g[g["split"] == split]
            if side:
                g = g[g["side"] == side]
            if len(g):
                ms.append(float((g["r"] + g["fund_r"].fillna(0)).mean()))
        out[kind] = {"mean": round(float(np.mean(ms)), 4), "max": round(float(np.max(ms)), 4), "n": len(ms)} if ms else None
    return out


def beats(version_mean: float, ctl: dict | None) -> bool | None:
    if not ctl:
        return None
    return bool(version_mean >= ctl["mean"] + 0.03 and version_mean > ctl["max"])


def passrule(t: pd.DataFrame, ctr: dict, side: str | None = None, intraday: bool = True) -> dict:
    """The brief's paper-route rule, itemised (design / validation)."""
    d, v = t[t["split"] == "design"], t[t["split"] == "validation"]
    cd, cv = cell(d), cell(v)
    v = v[~v["x2"]]
    ctl_d, ctl_v = ctrl_means(ctr, "design"), ctrl_means(ctr, "validation")
    items = {}
    items["D: n>=30 (or 20 days)"] = cd.get("n", 0) >= 30 or cd.get("days", 0) >= 20
    items["D: mean>0, b5>0"] = bool(cd.get("n") and cd["mean"] > 0 and cd["b5"] > 0)
    items["D: PF>=1.2"] = bool(cd.get("pf") and cd["pf"] >= 1.2)
    items["D: 2x>0"] = bool(cd.get("n") and cd["mean2"] is not None and cd["mean2"] > 0)
    items["D: beats rand+shift"] = bool(cd.get("n") and beats(cd["mean"], ctl_d["rand"]) and beats(cd["mean"], ctl_d["shift"]))
    items["V: n>=30 (or 20 days)"] = cv.get("n", 0) >= 30 or cv.get("days", 0) >= 20
    items["V: mean>0"] = bool(cv.get("n") and cv["mean"] > 0)
    items["V: 2x>0"] = bool(cv.get("n") and cv["mean2"] is not None and cv["mean2"] > 0)
    items["V: PF>=1.1"] = bool(cv.get("pf") and cv["pf"] >= 1.1)
    items["V: ex best 3 coins+10 days>0"] = bool(cv.get("ex3c10d") is not None and cv["ex3c10d"] > 0)
    items["V: beats rand"] = bool(cv.get("n") and beats(cv["mean"], ctl_v["rand"]))
    yrs = v.groupby("year")["R"].agg(["count", "mean"])
    yrs = yrs[yrs["count"] >= 10]
    items["V: >=3 years positive (years with 10+ trades)"] = bool((yrs["mean"] > 0).sum() >= 3)
    return {"items": items, "pass": all(items.values()), "design": cd, "validation": cv, "ctl_d": ctl_d, "ctl_v": ctl_v,
            "years": {int(k): [int(x["count"]), round(float(x["mean"]), 3)] for k, x in yrs.iterrows()}}


def table_cells(t: pd.DataFrame, by: str, years_d: float, years_v: float, extra: list | None = None) -> list[str]:
    rows = []
    keys = sorted(t[by].unique())
    for k in keys:
        for side in ("long", "short"):
            s = t[(t[by] == k) & (t["side"] == side)]
            if s.empty:
                continue
            cd, cv = cell(s[s["split"] == "design"], boot=False), cell(s[s["split"] == "validation"], boot=False)
            rows.append(f"| {by}={k} | {side} | {fmt(cd)} | {fmt(cv)} |")
    return rows


# ── demo account ────────────────────────────────────────────────────────────────────────────────────────────
def demo(t: pd.DataFrame, risk_pct: float, col: str = "R", limits: bool = False, equity0: float = 100_000.0, seed: int = 0) -> dict:
    """Equity compounding on realised P&L. limits=False: the paper rule (one position per coin, no portfolio limits).
    limits=True: config/risk.yaml: open risk <= 5% of equity, no new entry after a 3% loss on the UTC day, position value
    <= 20% of equity (size scaled down), new entries halted 7 days after a 15% drawdown from peak (peak reset after)."""
    if t.empty:
        return {"final_pct": 0.0, "max_dd_pct": 0.0, "taken": 0, "skipped": 0, "worst_month_pct": 0.0}
    t = t.sort_values("entry_time").reset_index(drop=True)
    ev = []
    for i, x in enumerate(t.itertuples()):
        ev.append((x.entry_time, 1, i))
        ev.append((x.exit_time, 0 if x.exit_time > x.entry_time else 2, i))
    rnd = np.random.default_rng(seed).random(len(t))  # same-time entries: random order (BRIEF method 6), not coin order
    ev.sort(key=lambda e: (e[0], e[1], rnd[e[2]]))
    eq, peak, halt_until = equity0, equity0, None
    day_start, day_eq0, day_key = {}, {}, None
    open_pos: dict[int, tuple[float, str]] = {}
    coin_open: set[str] = set()
    taken, skipped, curve = 0, 0, []
    rcol = t[col].to_numpy(float)
    ent, stp = t["entry"].to_numpy(float), t["stop"].to_numpy(float)
    sym = t["symbol"].to_numpy()
    dloss = {}
    for ts, kind, i in ev:
        if kind == 1:
            if sym[i] in coin_open:
                skipped += 1
                continue
            risk_amt = eq * risk_pct / 100
            if limits:
                d = ts.floor("D")
                if halt_until is not None and ts < halt_until:
                    skipped += 1
                    continue
                if halt_until is not None and ts >= halt_until:
                    peak, halt_until = eq, None
                if eq <= peak * 0.85:
                    halt_until = ts + pd.Timedelta("7D")
                    skipped += 1
                    continue
                if dloss.get(d, 0.0) <= -0.03 * day_eq0.setdefault(d, eq):
                    skipped += 1
                    continue
                dist = abs(ent[i] - stp[i])
                pos_val = risk_amt * ent[i] / dist if dist > 0 else np.inf
                if pos_val > 0.20 * eq:
                    risk_amt = 0.20 * eq * dist / ent[i]
                if sum(v[0] for v in open_pos.values()) + risk_amt > 0.05 * eq:
                    skipped += 1
                    continue
            open_pos[i] = (risk_amt, sym[i])
            coin_open.add(sym[i])
            taken += 1
        elif kind in (0, 2) and i in open_pos:
            risk_amt, s = open_pos.pop(i)
            coin_open.discard(s)
            pnl = risk_amt * rcol[i]
            eq += pnl
            peak = max(peak, eq)
            d = ts.floor("D")
            day_eq0.setdefault(d, eq - pnl)
            dloss[d] = dloss.get(d, 0.0) + pnl
            curve.append((ts, eq))
    if not curve:
        return {"final_pct": 0.0, "max_dd_pct": 0.0, "taken": taken, "skipped": skipped, "worst_month_pct": 0.0}
    c = pd.Series([v for _, v in curve], index=pd.DatetimeIndex([k for k, _ in curve]))
    dd = float((c / c.cummax().clip(lower=equity0) - 1).min() * 100)
    me = c.groupby(c.index.tz_localize(None).to_period("M")).last()
    mret = me.pct_change()
    mret.iloc[0] = me.iloc[0] / equity0 - 1
    return {"final_pct": round((eq / equity0 - 1) * 100, 1), "max_dd_pct": round(dd, 1), "taken": taken, "skipped": skipped,
            "worst_month_pct": round(float(mret.min() * 100), 1)}


def demo_row(t: pd.DataFrame, seeds: int = 9) -> dict:
    """Both readings at 1% and 0.25% risk, 1x and 2x costs, whole window; median over `seeds` same-time orderings
    (final %, max DD %, trades taken / skipped, worst month %); p5-p95 of the final % in `rng`."""
    out = {}
    for rp in (1.0, 0.25):
        for lim in (False, True):
            for x2, nm in ((False, "1x"), (True, "2x")):
                sub = t[t["x2"] == x2]
                rs = [demo(sub, rp, "R", lim, seed=k) for k in range(seeds if lim else 3)]
                fin = np.array([r["final_pct"] for r in rs])
                mid = sorted(rs, key=lambda r: r["final_pct"])[len(rs) // 2]
                out[f"{'L' if lim else 'P'} {rp}% {nm}"] = {**mid, "rng": [round(float(np.percentile(fin, 5)), 1), round(float(np.percentile(fin, 95)), 1)]}
    return out


def choose(t: pd.DataFrame, col: str, minn: int = 30, transform=None) -> dict:
    """Design-only gate: per side the values of `col` whose design trades number >= minn and average R > 0."""
    out = {}
    x = t.assign(_k=transform(t[col]) if transform else t[col])
    for side in ("long", "short"):
        s = x[(x["side"] == side) & (x["split"] == "design") & (~x["x2"])]
        keep = [(v.item() if hasattr(v, "item") else v) for v, g in s.groupby("_k") if len(g) >= minn and g["R"].mean() > 0]
        out[side] = keep
    return out


def state_table(t: pd.DataFrame, col: str, transform=None, names: dict | None = None) -> list[str]:
    x = t.assign(_k=transform(t[col]) if transform else t[col])
    rows = ["| state | side | design | validation |", "|---|---|---|---|"]
    for k in sorted(x["_k"].unique(), key=str):
        for side in ("long", "short"):
            s = x[(x["_k"] == k) & (x["side"] == side)]
            if s.empty:
                continue
            cd, cv = cell(s[s["split"] == "design"], boot=False), cell(s[s["split"] == "validation"], boot=False)
            nm = (names or {}).get(k, k)
            rows.append(f"| {col}={nm} | {side} | {fmt(cd)} | {fmt(cv)} |")
    return rows
