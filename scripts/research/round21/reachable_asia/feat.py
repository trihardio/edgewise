"""Facts per name at rebalance days (known at that close), their forward return, and what each earned by era.  feat.py <mkt> <step days> <min value a day>"""
import sys, numpy as np, pandas as pd
from pathlib import Path
from panel import ff, dead
H = Path(__file__).resolve().parent; D = H / "data"
import warnings; warnings.filterwarnings("ignore")

def load(m):
    Z = np.load(D / f"{m}_panel.npz", allow_pickle=True); A = {k: Z[k] for k in Z.files if k not in ("names", "tick")}
    if m == "sg":
        for k in "ohlc": A[k] = A[k] * A["divadj"]  # total return, the ex-day gap standing in for the dividend
        A["can"] = A.pop("two") & np.isfinite(A["buy"]) & np.isfinite(A["sell"])
    elif m in ("hk", "my"): A["can"] = np.isfinite(A["c"])
    else:  # memory: leave out names that never traded enough in any 60 days to enter the universe
        T = len(A["c"]); k = np.zeros(A["c"].shape[1], bool)
        for a in range(0, T - 60, 20): k |= np.nansum(A["val"][a:a + 80], 0) / 60 > 1.5e5
        for x in list(A):
            if A[x].ndim == 2: A[x] = A[x][:, k].astype("float32")
        A["codes"] = A["codes"][k]; A["can"] = np.isfinite(A["c"])
    A["buy"], A["sell"] = np.nan_to_num(A["buy"], nan=.05), np.nan_to_num(A["sell"], nan=.05); return A

def rmean(a, n):
    x = np.cumsum(np.nan_to_num(a), axis=0, dtype="float64"); y = x.copy(); y[n:] -= x[:-n]; return (y / n).astype("float32")

def facts(A, days, m):
    """dict name -> (len(days) x names); all use rows <= day"""
    c = ff(A["c"]); tr = np.isfinite(A["c"]); lr = np.zeros_like(c); lr[1:] = np.log(c[1:] / c[:-1]); lr = np.clip(np.nan_to_num(lr), -1, 1); val = np.nan_to_num(A["val"])
    first = np.where(tr.any(0), tr.argmax(0), len(c)); F = {}; g = lambda a: a[days]
    back = lambda n: c[days] / c[np.maximum(days - n, 0)] - 1
    F["r5"], F["r20"], F["r60"] = back(5), back(20), back(60); F["r120_5"] = c[days - 5] / c[np.maximum(days - 120, 0)] - 1; F["r250_20"] = c[days - 20] / c[np.maximum(days - 250, 0)] - 1
    v = rmean(lr**2, 60); F["vol60"] = np.sqrt(g(v)); F["vol250"] = np.sqrt(g(rmean(lr**2, 250)))
    hi = np.stack([np.nanmax(c[max(0, t - 249):t + 1], axis=0) for t in days]); F["hi250"] = c[days] / hi
    F["max20"] = np.stack([lr[max(0, t - 19):t + 1].max(0) for t in days]); up = rmean((lr > 0).astype("float32"), 60); F["up60"] = g(up); F["zero60"] = g(rmean((lr == 0).astype("float32"), 60))
    m60 = rmean(val, 60); F["value"] = g(m60); F["surge"] = g(rmean(val, 5)) / g(m60); F["surge20"] = g(rmean(val, 20)) / g(rmean(val, 250)); F["amihud"] = g(rmean(np.abs(lr), 60)) / g(m60)
    F["price"] = A["raw"][days]; F["age"] = np.where(days[:, None] - first > 0, days[:, None] - first, np.nan).astype("float32")
    t60 = g(rmean(tr.astype("float32"), 60)); F["traded60"] = t60
    gap = np.zeros_like(c); o = np.where(np.isfinite(A["o"]), A["o"], c); gap[1:] = np.clip(np.nan_to_num(np.log(o[1:] / c[:-1])), -.5, .5); F["night60"] = g(rmean(gap, 60)); F["day60"] = g(rmean(lr - gap, 60))
    rng = (ff(A["h"]) - ff(A["l"])) ; cl = np.where(rng > 0, (c - ff(A["l"])) / np.where(rng > 0, rng, 1), .5); F["clpos20"] = g(rmean(cl.astype("float32"), 20))
    if m == "sg":
        F["spread"] = g(rmean(np.nan_to_num(A["spr"], nan=.1), 20)); F["cd"] = A["cd"][days].astype("float32"); F["xd90"] = np.stack([A["xd"][max(0, t - 89):t + 1].any(0) for t in days]).astype("float32"); F["xd370"] = np.stack([A["xd"][max(0, t - 259):t + 1].sum(0) for t in days]).astype("float32")
    if m in ("hk", "my"): del F["price"]; F["xd90"] = np.stack([A["xd"][max(0, t - 89):t + 1].any(0) for t in days]).astype("float32"); F["xd370"] = np.stack([A["xd"][max(0, t - 259):t + 1].sum(0) for t in days]).astype("float32")
    if m == "au" and (D / "asic.parquet").exists():
        s = pd.read_parquet(D / "asic.parquet"); s = s[s.code.isin(A["codes"])].drop_duplicates(["date", "code"]); dt = pd.DatetimeIndex(A["dates"])
        for k in ("pct", "issue"):
            w = s.pivot(index="date", columns="code", values=k).reindex(columns=A["codes"]); w.index = w.index + pd.offsets.BDay(5)  # public four business days later
            w = w.ffill(limit=6).reindex(dt[days], method="ffill", tolerance=pd.Timedelta("12D")).to_numpy("float32"); F["short" if k == "pct" else "issue"] = w
        F["mcap"] = F["issue"] * F["price"]
    return F

def forward(A, days, dd, L):
    """return from the close after the signal to the close after the next signal; dead names keep last price less the charged loss"""
    c = ff(A["c"]); T = len(c); a = np.minimum(days + 1, T - 1); b = np.r_[a[1:], T - 1]; r = c[b] / c[a] - 1
    for i in range(len(days)):
        z = (dd >= 0) & (dd < b[i]); r[i, z] = (1 + r[i, z]) * (1 - L[z]) - 1; r[i, (dd >= 0) & (dd <= a[i])] = np.nan
    return r

if __name__ == "__main__":
    m, step, mn = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); A = load(m); dt = pd.DatetimeIndex(A["dates"]); T = len(dt); days = np.arange(260, T - 2, step); dd, L = dead(A["c"]); F = facts(A, days, m); R = forward(A, days, dd, L)
    tr = np.isfinite(A["c"])[days]; ok = (F["traded60"] > .85) & (F["value"] > mn) & tr & np.isfinite(R) & (A["raw"][days] > 0)
    if "ord" in A: ok &= A["ord"][None, :].astype(bool)
    y = dt[days].year.to_numpy(); q = np.quantile(np.arange(len(days)), [0, 1 / 3, 2 / 3, 1]).astype(int); E = [slice(q[i], q[i + 1]) for i in range(3)]
    base = np.array([R[i, ok[i]].mean() for i in range(len(days))]); per = 250 / step
    cst = (A["buy"] + A["sell"])[days]
    print(m, "step", step, "names", [int(ok[e].sum(1).mean()) for e in E], "eras", [f"{y[e][0]}-{y[e][-1]}" for e in E], "list %/yr", [round(100 * per * base[e].mean(), 1) for e in E], "round trip %", [round(100 * float(np.nanmean(cst[e][ok[e]])), 2) for e in E]); rows = []
    for k, f in F.items():
        top, bot, ic = (np.full(len(days), np.nan) for _ in range(3))
        for i in range(len(days)):
            j = np.where(ok[i] & np.isfinite(f[i]))[0]
            if len(j) < 40: continue
            rk = pd.Series(f[i, j]).rank().to_numpy() / len(j); r = R[i, j]; h, l = rk > .8, rk <= .2
            if h.sum() < 5 or l.sum() < 5: continue
            top[i], bot[i] = r[h].mean() - r.mean(), r[l].mean() - r.mean(); ic[i] = np.corrcoef(rk, pd.Series(r).rank())[0, 1]
        n = np.isfinite(ic).sum(); s = lambda a: [round(100 * per * np.nanmean(a[e]), 1) for e in E]
        rows.append((k, *s(top), *s(bot), round(np.nanmean(ic) / np.nanstd(ic) * np.sqrt(n), 1), round(np.nanmean(top) / np.nanstd(top) * np.sqrt(n), 1), round(np.nanmean(bot) / np.nanstd(bot) * np.sqrt(n), 1)))
    print(pd.DataFrame(rows, columns=["fact", "hi1", "hi2", "hi3", "lo1", "lo2", "lo3", "tIC", "tHi", "tLo"]).sort_values("tIC").to_string(index=False))
