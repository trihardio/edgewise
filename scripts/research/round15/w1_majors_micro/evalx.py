"""Pass checks, regime and year tables, Monte Carlo and the demo account (PREREG.md sections 6-8)."""
from __future__ import annotations

import numpy as np
import pandas as pd

import lib


def by_cells(t: pd.DataFrame) -> dict:
    if t is None or t.empty:
        return {}
    out = {}
    for col in ("regime", "fast"):
        g = t.groupby(t[col].fillna("na").astype(str))["R"]
        out[col] = {k: {"n": int(n), "meanR": round(float(m), 4)} for k, n, m in zip(g.size().index, g.size(), g.mean())}
    g = t.groupby(t["time"].dt.year)["R"]
    out["year"] = {int(k): {"n": int(n), "meanR": round(float(m), 4)} for k, n, m in zip(g.size().index, g.size(), g.mean())}
    return out


def check_design(st1: dict, st2: dict, ca: np.ndarray, cb: np.ndarray, mean_r: float) -> dict:
    c = {"trades>=30_or_days>=20": st1.get("n", 0) >= 30 or st1.get("days", 0) >= 20,
         "meanR>0": st1.get("meanR", -1) > 0, "boot5>0": st1.get("boot5", -1) > 0, "pf>=1.2": st1.get("pf", 0) >= 1.2,
         "2x>0": st2.get("meanR", -1) > 0,
         "beats_ctrl_a": bool(len(ca)) and mean_r > float(np.percentile(ca, 95)),
         "beats_ctrl_b": bool(len(cb)) and mean_r > float(np.percentile(cb, 95))}
    c["PASS"] = all(c.values())
    return c


def check_validation(t: pd.DataFrame, st1: dict, st2: dict, ca: np.ndarray) -> dict:
    if t is None or t.empty:
        return {"PASS": False}
    sym_means = [v for v in st1["by_sym"].values()]
    yr = t.groupby(t["time"].dt.year)["R"].agg(["mean", "size"])
    yr = yr[(yr.index < 2026) | (yr["size"] >= 10)]
    pos_years = int((yr["mean"] > 0).sum())
    c = {"trades>=30_or_days>=20": st1["n"] >= 30 or st1["days"] >= 20, "meanR>0": st1["meanR"] > 0,
         "2x>0": st2["meanR"] > 0, "pf>=1.1": st1["pf"] >= 1.1,
         "without_best_coin>0": len(sym_means) == 2 and min(sym_means) > 0,
         "without_best_10_days>0": st1["noTop10d"] > 0,
         "beats_ctrl_a": bool(len(ca)) and st1["meanR"] > float(np.percentile(ca, 95)),
         "years_positive>=3_of_traded": pos_years >= min(3, len(yr))}
    c["years"] = {int(k): round(float(v), 4) for k, v in yr["mean"].items()}
    c["PASS"] = all(v for k, v in c.items() if k != "years")
    return c


def _dd(path_r: np.ndarray, risk: float) -> float:
    eq = np.concatenate([[1.0], np.cumprod(1 + risk * path_r)])
    return float((eq / np.maximum.accumulate(eq) - 1).min() * 100)


def _first_hit(path_r: np.ndarray, lo: float = -5, hi: float = 5) -> int:
    cs = np.cumsum(path_r)
    a = np.argmax(cs <= lo) if (cs <= lo).any() else 10**9
    b = np.argmax(cs >= hi) if (cs >= hi).any() else 10**9
    return -1 if a < b else (1 if b < a else 0)


def monte_carlo(t: pd.DataFrame, n: int = 5000, seed: int = 15) -> dict:
    """Day-clustered bootstrap of the signal list (unfilled = 0R): days drawn with replacement, each day's trades kept
    together, days in random order."""
    if t is None or t.empty:
        return {}
    t = t.sort_values("time")
    days = [g["R"].to_numpy(float) for _, g in t.groupby(t["time"].dt.floor("D"))]
    rng = np.random.default_rng(seed)
    m, tot, d25, d1, hit = [], [], [], [], []
    for _ in range(n):
        pick = rng.integers(0, len(days), size=len(days))
        path = np.concatenate([days[i] for i in pick])
        m.append(path.mean())
        tot.append(path.sum())
        d25.append(_dd(path, 0.0025))
        d1.append(_dd(path, 0.01))
        hit.append(_first_hit(path))
    pc = lambda x: [round(float(np.percentile(x, q)), 4) for q in (5, 50, 95)]
    hit = np.array(hit)
    return {"draws": n, "meanR_5_50_95": pc(m), "totalR_5_50_95": pc(tot), "maxDD_pct_0.25_5_50_95": pc(d25),
            "maxDD_pct_1_5_50_95": pc(d1), "P(-5R before +5R)": float((hit == -1).mean()),
            "P(+5R before -5R)": float((hit == 1).mean()), "P(neither)": float((hit == 0).mean())}


def demo(t: pd.DataFrame, risk_pct: float, limits: dict, shuffle: int = 0, seed: int = 15) -> dict:
    """100,000 USDT, risk_pct of current equity per filled trade, P&L booked at the exit. config/risk.yaml account
    limits: max_open_risk_pct (open positions x risk), max_daily_loss_pct (no new entry that UTC day once realised
    loss reaches it), drawdown_halt_pct (reported, the book is not stopped). One position per coin is already
    enforced by the signal list. `shuffle` > 0: also report the 95th percentile max drawdown when same-day exits are
    booked in random order."""
    f = t[t["filled"]].copy() if t is not None and not t.empty else pd.DataFrame()
    if f.empty:
        return {"trades": 0}
    f = f.sort_values("fill_min").reset_index(drop=True)
    risk = risk_pct / 100

    def book(order_rng=None):
        eq, peak, mdd, open_pos, taken = 1.0, 1.0, 0.0, [], []
        day, day_start, day_real = None, 1.0, 0.0
        halt_hit = None
        ev = []
        for i, r in f.iterrows():
            ev.append((r.fill_min, 1, i))
            ev.append((max(r.exit_min, r.fill_min + 0.5), 0, i))   # a trade stopped in its fill minute exits after its entry
        ev.sort(key=lambda x: (x[0], x[1]))
        if False:                      # replaced: see the shuffle block below
            ex = [e for e in ev if e[1] == 0]
            byday = {}
            for e in ex:
                byday.setdefault(e[0] // 1440, []).append(e)
            for d, lst in byday.items():
                mins = sorted(e[0] for e in lst)
                order_rng.shuffle(lst)
                byday[d] = [(m, 0, e[2]) for m, e in zip(mins, lst)]
            ev = sorted([e for e in ev if e[1] == 1] + [e for l in byday.values() for e in l], key=lambda x: (x[0], x[1]))
        size = {}
        for m, kind, i in ev:
            d = m // 1440
            if d != day:
                day, day_start, day_real = d, eq, 0.0
            if kind == 1:
                if day_real <= -limits["max_daily_loss_pct"] / 100 * day_start:
                    continue
                if (len(open_pos) + 1) * risk * 100 > limits["max_open_risk_pct"]:
                    continue
                size[i] = risk * eq
                open_pos.append(i)
                taken.append(i)
            elif i in size:
                pnl = size.pop(i) * f.at[i, "R"]
                open_pos.remove(i)
                eq += pnl
                day_real += pnl
                peak = max(peak, eq)
                dd = (eq / peak - 1) * 100
                if dd < mdd:
                    mdd = dd
                if halt_hit is None and dd <= -limits["drawdown_halt_pct"]:
                    halt_hit = str(lib.ts(m).date())
        return eq, mdd, taken, halt_hit

    eq, mdd, taken, halt = book()
    yrs = max((f["fill_min"].max() - f["fill_min"].min()) / 1440 / 365.25, 0.5)
    lev = (risk / f["S"]).to_numpy()
    out = {"trades": len(taken), "skipped_by_limits": int(len(f) - len(taken)), "total_pct": round((eq - 1) * 100, 2),
           "cagr_pct": round(((eq) ** (1 / yrs) - 1) * 100, 2), "max_dd_pct": round(mdd, 2), "trades_per_year": round(len(taken) / yrs, 1),
           "drawdown_halt_15pct_hit": halt, "leverage_median": round(float(np.median(lev)), 2),
           "share_trades_leverage_gt_3x": round(float((lev > 3).mean()), 3)}
    if shuffle:
        # the trades the book took, P&L booked by exit day with a random order inside each day (no other limits)
        tk = f.loc[taken].assign(day=lambda x: x["exit_min"] // 1440).sort_values("exit_min")
        rng = np.random.default_rng(seed)
        groups = [g["R"].to_numpy(float) for _, g in tk.groupby("day", sort=True)]
        dds = []
        for _ in range(shuffle):
            path = np.concatenate([rng.permutation(g) for g in groups])
            dds.append(_dd(path, risk))
        out["max_dd_pct_sameday_shuffle_p5_worst"] = round(float(np.percentile(dds, 5)), 2)
        out["max_dd_pct_exit_order_no_limits"] = round(_dd(tk["R"].to_numpy(float), risk), 2)
    return out
