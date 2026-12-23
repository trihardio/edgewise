"""Rows against the study's own, fairer baselines, price buckets, delisting rule, other start days."""
import json, sys
import numpy as np, pandas as pd
import ranges as R
from data import ROOT
fit = json.load(open(ROOT/"config/horizons/idx_stock.json"))["families"]; FN = ["calm", "middle", "wild"]; T0 = np.datetime64("2024-07-01")
def run(P, sp, ph, kinds=("m",)):
    h, st = R.SP[sp]; d = R.frame(P, h, st, ph); n = len(d["y"]); q = {k: np.full((n, 5), np.nan) for k in kinds}
    for f, fn in enumerate(FN):
        i = np.flatnonzero(d["fam"] == f); g = {k: a[i] for k, a in d.items()}; a, b, r = fit[fn]["spans"][sp]["mix"]; k = fit[fn]["spans"][sp]["k"]
        s = np.sqrt(h*(a*g["fast"] + b*g["medium"] + (1-a-b)*g[r])); one = np.ones(len(i))
        for w in kinds:
            sc, kk = {"m": (s, k), "B0": (one, 0), "B0pool": (one, 1e9), "B1pool": (np.sqrt(h*g["fast"]), 1e9), "slowpool": (np.sqrt(h*g["slow"]), 1e9), "normal": (s, 1e9)}[w]
            q[w][i] = R.forecast(None, g["y"]/sc, sc, g["date"], g["end"], g["key"], min(st, h)/h, kk, range(2024, 2027))
    ok = np.isfinite(d["y"]) & (d["date"] >= T0) & np.isfinite(q["m"][:, 0]); return d, q, ok
held = lambda d, q, m: round(float(100*((d["y"][m] >= q[m, 0]) & (d["y"][m] <= q[m, 4])).mean()), 1)
P = R.panel()
if __name__ == "__main__" and "rows" in sys.argv:
    for sp in ("1d", "1m", "3m"):
        h, st = R.SP[sp]; d = R.frame(P, h, st, 0); a = pd.DataFrame({"key": P[0].columns.to_numpy()[d["key"]], "date": d["date"], "y2": d["y"], "f2": d["fast"], "s2": d["slow"], "end2": d["end"]})
        b = pd.read_parquet(ROOT/f"data/results/research/horizons/idx_rows_{sp}.parquet", columns=["key", "date", "end", "y", "fast", "slow"]); m = a.merge(b, on=["key", "date"], how="outer", indicator=True)
        k = m[m._merge == "both"]; print(sp, m._merge.value_counts().to_dict(), "max |y diff|", np.nanmax((k.y-k.y2).abs()), "nan mismatch", int((k.y.isna() != k.y2.isna()).sum()), "end differs", int(((k.end != k.end2) & k.end.notna()).sum()), "slow rel", np.nanmax((k.slow.clip(lower=.005**2)/k.s2-1).abs()))
if __name__ == "__main__" and "base" in sys.argv:
    for sp in R.SP:
        d, q, ok = run(P, sp, 0, ("m", "B0pool", "B1pool", "slowpool")); L = {k: R.pin(d["y"][ok], v[ok]) for k, v in q.items()}; o = []
        for k in ("B0pool", "B1pool", "slowpool"):
            lo, hi, _ = R.boot(d["date"][ok], L[k]-L["m"], R.SP[sp][0]); o.append(f"{k} {100*(1-L['m'].mean()/L[k].mean()):.2f} [{100*lo/L[k].mean():.2f},{100*hi/L[k].mean():.2f}] held {held(d, q[k], ok)}")
        print(sp, " | ".join(o), flush=True)
        raw = d["raw"]; B = [(0, 49), (50, 50), (51, 55), (56, 100), (101, 200), (201, 500), (501, 1e9)]; y = d["y"]
        print("   price", " ".join(f"{int(a)}-{int(b)}:{held(d, q['m'], m)}%(n{m.sum()},lo{100*(y[m] < q['m'][m, 0]).mean():.0f},hi{100*(y[m] > q['m'][m, 4]).mean():.0f})" for a, b in B for m in [ok & (raw >= a) & (raw <= b)] if m.sum()))
if __name__ == "__main__" and "phase" in sys.argv:
    for sp, (h, st) in R.SP.items(): print(sp, "held by start day", [held(d, q["m"], ok) for ph in range(1, st) for d, q, ok in [run(P, sp, ph)]], flush=True)
if __name__ == "__main__" and "delist" in sys.argv:
    for dl, sold in ((.1, R.GONE_OK), (1., R.GONE_OK), (.01, set()), (.1, R.GONE_OK | {"RMBA"})):
        P = R.panel(dl, sold); print("left on delisting", dl, len(sold), {sp: held(d, q["m"], ok) for sp in R.SP for d, q, ok in [run(P, sp, 0)]}, flush=True)
