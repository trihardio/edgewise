"""Part A step 4-5: metrics per strategy / window / universe from run_trades.py output; verdicts. -> OUT/metrics.json, tables.md"""
from __future__ import annotations

import json
import pickle
import sys

import numpy as np
import pandas as pd

import w1_common as w

MEASURE_AFTER = 60  # sessions of warm-up
RNG_SEED, BOOT = 13, 5000


def sessions(window: str) -> pd.DatetimeIndex:
    U = pickle.load(open(w.OUT / "universe.pkl", "rb"))[window]
    lo, hi = (pd.Timestamp(x) for x in w.WINDOWS[window])
    s = U["top60"].index
    return s[(s >= lo) & (s <= hi)]


def clean(t: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    info = {"raw": len(t), "jump_span": int(t["jump_span"].sum()), "lock_entry": int(t["lock_entry"].sum()),
            "post_jump60_kept": int((t["post_jump"] & ~t["jump_span"] & ~t["lock_entry"]).sum()),
            "lock_exit_kept": int(t["lock_exit"].sum()),
            "exit_shifted": int(t["exit_shifted"].sum()),
            "shift_cost_r": round(float((t["r"] - t["r0"]).sum()), 2)}
    t = t[~t["jump_span"] & ~t["lock_entry"]]
    return t, info


def boot(t: pd.DataFrame, seed: int = RNG_SEED) -> tuple[float, float]:
    if t.empty:
        return float("nan"), float("nan")
    g = t.groupby("entry_day")["r"].agg(["sum", "count"])
    s, c = g["sum"].to_numpy(), g["count"].to_numpy()
    rng = np.random.default_rng(seed)
    ix = rng.integers(0, len(g), (BOOT, len(g)))
    m = s[ix].sum(1) / c[ix].sum(1)
    return float(np.percentile(m, 5)), float((m > 0).mean())


def pf(r: np.ndarray) -> float:
    lo = -r[r <= 0].sum()
    return float(r[r > 0].sum() / lo) if lo > 0 else float("inf")


def stats(t: pd.DataFrame, years: float) -> dict:
    n = len(t)
    if n == 0:
        return {"n": 0}
    r = t["r"].to_numpy(float)
    win, loss = r[r > 0], r[r <= 0]
    aw = win.mean() if len(win) else 0.0
    al = -loss.mean() if len(loss) else 0.0
    p5, pg0 = boot(t)
    return {"n": n, "per_year": round(n / years, 1), "days": int(t["entry_day"].nunique()),
            "win_pct": round(100 * len(win) / n, 1), "be_win_pct": round(100 * al / (aw + al), 1) if aw + al > 0 else None,
            "mean_r": round(float(r.mean()), 3), "mean_pct": round(float(t["pct"].mean()), 2),
            "hit3_pct": round(100 * float((t["pct"] >= 3).mean()), 1), "pf": round(pf(r), 2),
            "avg_win_r": round(float(aw), 2), "avg_loss_r": round(float(-al), 2),
            "avg_bars": round(float(t["bars"].mean()), 1), "boot_p5": round(p5, 3), "boot_p_gt0": round(pg0, 3)}


def demo(t: pd.DataFrame) -> dict:
    recs = [{"symbol": x.code, "entry_time": int(x.entry_time.timestamp()), "exit_time": int(x.exit_time.timestamp()),
             "entry": float(x.entry), "stop": float(x.stop), "pct": float(x.pct)} for x in t.itertuples()]
    d = w.batch.demo_account(recs, 100_000_000.0, 100, "idx")
    return {} if not d else {k: d[k] for k in ("return_pct", "max_drawdown_pct", "taken", "skipped")}


def analyse(t1: pd.DataFrame, t2: pd.DataFrame, years: float) -> dict:
    out = stats(t1, years)
    if not out["n"]:
        return out
    out["demo"] = demo(t1)
    by = {}
    for y, g in t1.groupby(pd.to_datetime(t1["entry_day"]).dt.year):
        by[int(y)] = {"n": len(g), "mean_r": round(float(g["r"].mean()), 3), "win_pct": round(100 * float((g["r"] > 0).mean()), 1)}
    out["by_year"] = by
    tot = t1.groupby("code")["r"].sum().sort_values(ascending=False)
    k = max(1, int(np.ceil(0.05 * len(tot))))
    rest = t1[~t1["code"].isin(tot.index[:k])]
    out["no_best5_k"], out["no_best5_mean_r"] = k, round(float(rest["r"].mean()), 3) if len(rest) else None
    out["top_stock_share_of_R"] = round(float(tot.iloc[0] / tot[tot > 0].sum()), 2) if (tot > 0).any() else None
    if len(t2):
        r2 = t2["r"].to_numpy(float)
        out["x2_mean_r"], out["x2_pf"], out["x2_n"] = round(float(r2.mean()), 3), round(pf(r2), 2), len(t2)
    return out


def verdict(m: dict) -> tuple[str, list[str]]:
    if not m.get("n"):
        return "FAILS", ["no trades"]
    c = {"mean_r>0": m["mean_r"] > 0, "boot_p5>0": m["boot_p5"] > 0, "pf>=1.3": m["pf"] >= 1.3,
         "x2>0": m.get("x2_mean_r", -1) > 0}
    return ("HOLDS" if all(c.values()) else "FAILS"), [k for k, v in c.items() if not v]


def main() -> None:
    res: dict = {}
    for window in (("replay",) if w.SCALED else ("replay", "design")):
        allt = pd.read_pickle(w.OUT / f"trades_{window}{w.SUFFIX}.pkl")
        ss = sessions(window)
        start, end = ss[MEASURE_AFTER], ss[-1]
        years = (end - start).days / 365.25
        res[window] = {"measure_start": str(start.date()), "end": str(end.date()), "years": round(years, 2), "strat": {}}
        for s in w.STRATS:
            res[window]["strat"][s] = {}
            for u in ("A", "B"):
                base = allt[(allt.strat == s) & (allt.uni == u)]
                t1, info = clean(base[base.k == 1.0])
                t2, _ = clean(base[base.k == 2.0])
                m = analyse(t1, t2, years)
                m["clean"] = info
                if window == "replay" and u == "A":
                    m["verdict"], m["failed"] = verdict(m)
                res[window]["strat"][s][u] = m
    json.dump(res, open(w.OUT / f"metrics{w.SUFFIX}.json", "w"), indent=1, default=str)
    print("ok")


if __name__ == "__main__":
    main()
