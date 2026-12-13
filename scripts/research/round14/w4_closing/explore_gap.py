"""Exploratory, DESIGN period only (not a version, no finalist can come from it): where does the markdown reversal happen?
Buy at the print, look at the next open and the rest of the next morning. Writes explore_gap.json."""
import json, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core
pool = pickle.load(open(core.WORK / "pool.pkl", "rb"))
days = pd.read_parquet(core.WORK / "days.parquet").set_index(["code", "date"])
rows = []
for (c, d), p in pool.items():
    if d > core.DESIGN_END or (c, d) not in days.index:
        continue
    L = days.at[(c, d), "last_c"]
    if not np.isfinite(L):
        continue
    P = p["cp"]; o = float(p["open"][0]); s1c = float(p["close"][p["s1_end"]])
    hi = float(p["high"][: p["s1_end"] + 1].max())
    rows.append((c, d, L, P, o, s1c, hi, core.tick(o)))
x = pd.DataFrame(rows, columns=["code", "date", "L", "P", "o", "s1c", "hi", "tk"])
x["md"] = 100 * (x.L - x.P) / x.L
x["gap_pct"] = 100 * (x.o - x.P) / x.P                 # print -> next open
x["s1_pct"] = 100 * (x.s1c - x.P) / x.P                # print -> end of next morning session
x["open_sell_net"] = 100 * ((x.o - x.tk) - x.P - (core.BUY * x.P + core.SELL * (x.o - x.tk))) / x.P   # buy print, sell at open - 1 tick, fees
x["s1_sell_net"] = 100 * ((x.s1c - x.tk) - x.P - (core.BUY * x.P + core.SELL * (x.s1c - x.tk))) / x.P
x["recov_open"] = (x.o - x.P) / (x.L - x.P)           # share of the gap closed at the open
out = {"all_U_days": {"n": len(x), "gap_pct_mean": float(x.gap_pct.mean()), "open_sell_net_mean": float(x.open_sell_net.mean())}}
for lo, hi in ((0, 0.5), (0.5, 1), (1, 1.5), (1.5, 2), (2, 2.5), (2.5, 99)):
    s = x[(x.md >= lo) & (x.md < hi)]
    out[f"md[{lo},{hi})"] = {"n": len(s), "days": int(s.date.nunique()), "gap_pct_mean": round(float(s.gap_pct.mean()), 3), "gap_pct_median": round(float(s.gap_pct.median()), 3),
        "open_sell_net_mean": round(float(s.open_sell_net.mean()), 3), "s1_sell_net_mean": round(float(s.s1_sell_net.mean()), 3),
        "share_open_ge_L": round(float((s.o >= s.L).mean()), 3), "median_recov_open": round(float(s.recov_open.median()), 3),
        "share_open_gt_print": round(float((s.o > s.P).mean()), 3)}
for X in (2.0, 2.5):
    s = x[x.md >= X]
    out[f"md>={X}"] = {"n": len(s), "days": int(s.date.nunique()), "gap_pct_mean": round(float(s.gap_pct.mean()), 3), "open_sell_net_mean": round(float(s.open_sell_net.mean()), 3),
                       "open_sell_net_p05_dayboot": None}
    g = s.groupby("date")["open_sell_net"].agg(["sum", "count"]); rng = np.random.default_rng(14)
    idx = rng.integers(0, len(g), (2000, len(g))); m = g["sum"].to_numpy()[idx].sum(1) / g["count"].to_numpy()[idx].sum(1)
    out[f"md>={X}"]["open_sell_net_p05_dayboot"] = round(float(np.percentile(m, 5)), 3)
json.dump(out, open(core.HERE / "explore_gap.json", "w"), indent=1)
for k, v in out.items():
    print(k, {a: b for a, b in v.items()})
