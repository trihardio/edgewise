"""Validation: picks survivors among the versions the training stages chose, then runs the finalist checks.

  python select_val.py pick <k>     validation stats (fast path) for the top-k training versions -> validation.jsonl
  python select_val.py check <vid>  every finalist check for one survivor -> checks.jsonl

Survivor rule (fixed before any validation number is read): validation mean R > 0, t by entry day >= 2.5, every
validation year with trades positive, z any-day and z same-day >= 1.645 (the normal approximation of beating 95% of the
draws), at least 100 training + validation trades. Survivors then get the exact checks (check).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

import common as C  # noqa: E402
import space as P  # noqa: E402
import stage as G  # noqa: E402

VLOG, CLOG = C.OUT / "validation.jsonl", C.OUT / "checks.jsonl"


def survives(tr: dict, va: dict) -> tuple[bool, list[str]]:
    why = []
    if not va.get("n"):
        return False, ["no validation trades"]
    if (va.get("avg_r") or 0) <= 0:
        why.append("mean R <= 0")
    if (va.get("t_day") or 0) < 2.5:
        why.append("t < 2.5")
    if any(r <= 0 for _, (n, r) in va.get("years", {}).items()):
        why.append("a losing year")
    if (va.get("z_any") or -9) < 1.645:
        why.append("any-day z < 1.645")
    if (va.get("z_same") or -9) < 1.645:
        why.append("same-day z < 1.645")
    if tr.get("n", 0) + va.get("n", 0) < 100:
        why.append("< 100 trades")
    return not why, why


def pick(k: int, stages: list[str] | None = None) -> pd.DataFrame:
    import fast as F
    done = {json.loads(x)["vid"] for x in open(VLOG)} if VLOG.exists() else set()
    tab = G.table()
    tab = tab[tab["score"].notna()]
    if stages:
        tab = tab[tab["stage"].isin(stages)]
    tab = tab.sort_values("score", ascending=False)
    fam = tab["side"] + ":" + tab["conds"].apply(lambda c: next((x for x in c if x[:3] in ("don", "mac", "rsi", "bbl", "dd5",
                                                                                          "und", "bac", "up5", "ove", "bbh")), "sq"))
    keep = set(tab["vid"].head(k)) | set(tab.groupby(fam.to_numpy()).head(5)["vid"])  # top k plus the top 5 of each family
    tab = tab[tab["vid"].isin(keep)]
    recs = G.logged()
    F.ensure([recs[k]["v"] for k in tab["vid"] if k not in done], "val")
    rows = []
    for vid in tab["vid"]:
        r = recs[vid]
        if vid in done:
            continue
        va = F.stats(r["v"], "val", with_base=True)
        ok, why = survives(r["train"], va)
        rec = {"vid": vid, "v": r["v"], "stage": r["stage"], "train_score": r["score"], "train": r["train"],
               "val": va, "survives": ok, "why": why}
        C.log(rec, VLOG.name)
        rows.append(rec)
    return pd.DataFrame(rows)


# ── exact checks for one survivor ─────────────────────────────────────────────────────────────────────────
NEIGH = {  # one step either way on each parameter's grid
    "don": ["don10", "don20", "don30", "don55", "don100", "don200"],
    "e": ["e50", "e100", "e200"],
    "rs": ["rs20", "rs50", "rs100"], "rsroc": ["rsroc30", "rsroc90"],
    "xr30": ["xr30_5", "xr30_10"],
    "mkt_b": ["b50", "b100", "b200"], "mkt_br": ["br50_4", "br50_5", "br50_6"],
    "stop": [1.0, 1.5, 2.0, 2.5, 3.0, 4.0], "xm": [5, 10, 20, 40], "ms": [0, 1, 2, 3, 4, 5],
}


STEP_S = {  # short survivors: each parameter one step both ways where the grid allows
    "over20": ["over10", "over30"], "bbhi": ["bbhi15", "bbhi25", "bbhi14", "bbhi30"], "rsroc30": ["rsroc20", "rsroc60"],
    "xr30_10": ["xr30_5", "xr30_15", "xr20_10", "xr60_10"], "e100": ["e50", "e200"], "e50": ["e100"],
}
MKT_STEP = {"b50": ["b30", "b70"], "b100": ["b70", "b200"], "b200": ["b100"]}


def neighbours(v: dict) -> list[tuple[str, dict]]:
    v = P.full(v)
    if v["side"] == "S":
        out = []
        for c in v["conds"]:
            for alt in STEP_S.get(c, []):
                out.append((f"{c}->{alt}", {**v, "conds": [alt if z == c else z for z in v["conds"]]}))
        for alt in MKT_STEP.get(v["mkt"], []):
            out.append((f"mkt {v['mkt']}->{alt}", {**v, "mkt": alt}))
        for key, lst in (("stop", NEIGH["stop"]), ("xm", NEIGH["xm"]), ("ms", NEIGH["ms"]), ("cap", [30, 60, 90])):
            i = lst.index(v[key])
            out += [(f"{key} {v[key]}->{lst[j]}", {**v, key: lst[j]}) for j in (i - 1, i + 1) if 0 <= j < len(lst)]
        return out
    out = []

    def steps(lst, cur):
        i = lst.index(cur)
        return [lst[j] for j in (i - 1, i + 1) if 0 <= j < len(lst)]

    for c in v["conds"]:
        for fam in ("don", "e", "rs", "rsroc", "xr30"):
            if c in NEIGH[fam]:
                for alt in steps(NEIGH[fam], c):
                    out.append((f"{c}->{alt}", {**v, "conds": [alt if z == c else z for z in v["conds"]]}))
    for fam in ("mkt_b", "mkt_br"):
        if v["mkt"] in NEIGH[fam]:
            for alt in steps(NEIGH[fam], v["mkt"]):
                out.append((f"mkt {v['mkt']}->{alt}", {**v, "mkt": alt}))
    for key in ("stop", "xm", "ms"):
        for alt in steps(NEIGH[key], v[key]):
            out.append((f"{key} {v[key]}->{alt}", {**v, key: alt}))
    return out


def demo(T: pd.DataFrame, risk_pct: float) -> dict:
    from edgewise.backtest import batch
    risk = yaml.safe_load((C.ROOT / "config" / "risk.yaml").read_text())
    risk["account"] = {**risk.get("account", {}), "risk_per_trade_pct": risk_pct}
    cost = (T["entry"] * T["qty"]).abs()
    recs = [{"symbol": x.symbol, "entry_time": int(x.entry_time.timestamp()), "exit_time": int(x.exit_time.timestamp()),
             "entry": float(x.entry), "stop": float(x.stop), "pct": float(100 * x.pnl / c)}
            for x, c in zip(T.itertuples(), cost, strict=True) if c > 0]
    d = batch.demo_account(recs, 10000.0, 0, "crypto", risk=risk) or {}
    return {"ret": d.get("return_pct"), "dd": d.get("max_drawdown_pct"), "taken": d.get("taken"), "skipped": d.get("skipped")}


def mc95(T: pd.DataFrame, risk_pct: float) -> float:
    from edgewise.backtest.montecarlo import monte_carlo
    r = T.sort_values("exit_time")["r"].reset_index(drop=True)
    return round(monte_carlo(r, risk_pct)["dd95_pct"], 1)


def pick_risk(windows: dict[str, pd.DataFrame]) -> tuple[float, dict]:
    """Largest 0.05% step <= 1% with demo max DD <= 25% and MC dd95 <= 35% in every given window."""
    best, rows = None, {}
    for k in range(20, 0, -1):
        rp = round(0.05 * k, 2)
        ok = True
        rows[rp] = {}
        for w, T in windows.items():
            d, m = demo(T, rp), mc95(T, rp)
            rows[rp][w] = {**d, "mc95": m}
            ok &= (d["dd"] is not None and -d["dd"] <= 25) and m <= 35
        if ok:
            best = rp
            break
    return best, rows


def check(vid: str) -> dict:
    import controls_map as K
    import fast as F
    import verify as V
    v = G.logged()[vid]["v"]
    F.ensure([v] + [w for _, w in neighbours(v)], "val")
    F.ensure([v], "train")
    eng = V.engine_trades(v, 1.0)
    eng2 = V.engine_trades(v, 2.0)
    out: dict = {"vid": vid, "v": v}
    tr = eng[F.in_window(eng["entry_time"], "train", v)]
    va = eng[F.in_window(eng["entry_time"], "val", v)]
    va2 = eng2[F.in_window(eng2["entry_time"], "val", v)]
    fv = F.trades(v)
    fv = fv[F.in_window(fv["entry_time"], "val", v)]
    out["fast_vs_engine_val"] = {"fast": len(fv), "engine": len(va),
                                 "same_r_sum": bool(abs(fv["r"].sum() - va["r"].sum()) < 1e-6)}
    out["open_at_cut"] = int(((va["reason"] == "end_of_data") & (va["exit_time"] >= pd.Timestamp("2024-06-30", tz="UTC"))).sum())
    out["delisted_closed"] = int(((va["reason"] == "end_of_data") & (va["exit_time"] < pd.Timestamp("2024-06-30", tz="UTC"))).sum())
    yrs = (C.VAL_END - C.VAL_START).days / 365.25
    tt, nd = C.t_by_day(va)
    out["val"] = {**C.r_stats(va["r"].to_numpy()), "x2_avg_r": round(float(va2["r"].mean()), 4), "t_day": round(tt, 3),
                  "entry_days": nd, "per_yr": round(len(va) / yrs, 1), "coins": int(va["symbol"].nunique()),
                  "years": {int(y): [len(g), round(float(g.mean()), 3)] for y, g in va.groupby(va["entry_time"].dt.year)["r"]}}
    out["train"] = {**C.r_stats(tr["r"].to_numpy()), "per_yr": round(len(tr) / ((F.S.train_end(v) - F.TRAIN_LO).days / 365.25), 1)}
    out["pooled_trades"] = len(tr) + len(va)
    bc = va.groupby("symbol")["r"].sum().nlargest(3).index
    bm = va.groupby(va["entry_time"].dt.strftime("%Y-%m"))["r"].sum().nlargest(3).index
    out["without_best3_coins"] = round(float(va[~va["symbol"].isin(bc)]["r"].mean()), 4)
    out["without_best3_months"] = round(float(va[~va["entry_time"].dt.strftime("%Y-%m").isin(bm)]["r"].mean()), 4)
    out["best3_coins"], out["best3_months"] = list(bc), list(bm)
    out["random"] = K.draws(v, fv, "val", 200)
    nb = {}
    for name, w in neighbours(v):
        s = F.stats(w, "val", with_base=False)
        nb[name] = [s.get("n"), s.get("avg_r")]
        C.log({"vid": P.vid(w), "v": P.full(w), "stage": f"neighbour of {vid}", "val": s}, "neighbours.jsonl")
    out["neighbours"] = nb
    mg = {}
    for m in P.MANAGE:  # managed exits beside the plain version, on validation
        w = {**v, "man": m}
        F.ensure([w], "val")
        s = F.stats(w, "val", with_base=False)
        mg[m] = [s.get("n"), s.get("avg_r"), s.get("win"), s.get("be_win")]
    out["managed_beside"] = mg
    out["neighbours_all_positive"] = all((x[1] or 0) > 0 for x in nb.values())
    rp, rows = pick_risk({"train": tr, "val": va})
    out["risk_pct"] = rp
    out["risk_rows_at_pick"] = rows.get(rp)
    if rp:
        out["val_demo"] = demo(va, rp)
        out["val_mc95"] = mc95(va, rp)
        out["val_demo_by_year"] = {}
    out["val_demo_1pct"] = demo(va, 1.0)
    gates = {"random_any": out["random"]["any_pct"] >= 95, "random_same": out["random"]["same_pct"] >= 95,
             "t>=2.5": (tt or 0) >= 2.5, "years_positive": all(r > 0 for _, (n, r) in out["val"]["years"].items()),
             "neighbours": out["neighbours_all_positive"], "no_best3_coins": out["without_best3_coins"] > 0,
             "no_best3_months": out["without_best3_months"] > 0, "x2_costs": out["val"]["x2_avg_r"] > 0,
             ">=100 trades": out["pooled_trades"] >= 100, "risk_found": rp is not None}
    out["gates"], out["finalist"] = gates, all(gates.values())
    C.log(out, CLOG.name)
    return out


if __name__ == "__main__":
    if sys.argv[1] == "pick":
        d = pick(int(sys.argv[2]), sys.argv[3:] or None)
        print(len(d), "evaluated;", int(d["survives"].sum()) if len(d) else 0, "survive")
    elif sys.argv[1] == "check":
        r = check(sys.argv[2])
        print(json.dumps({k: r[k] for k in ("vid", "val", "random", "gates", "finalist", "risk_pct")}, default=str))
