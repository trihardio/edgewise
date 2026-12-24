"""Auction long/short book on minutes: baskets of the k lowest / highest of model2, entry at the opening print, exit at minute t. Equal weight a name, gross and net. -> data/ev2.parquet"""
import numpy as np, pandas as pd, glob
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
m = pd.concat([pd.read_parquet(f, columns=["time", "open", "high", "low", "close", "volume", "d", "ls"]) for f in sorted(glob.glob(str(D / "min/part_*.parquet")))]); et = m.time.dt.tz_localize("UTC").dt.tz_convert("America/New_York")
m["k"] = (et.dt.hour * 60 + et.dt.minute - 560).astype("int32"); m = m[(m.k >= 0) & (m.k < 81)]
pr = pd.read_parquet(D / "pred2.parquet", filters=[("d", ">=", pd.Timestamp(2017, 1, 1)), ("adv", ">=", 1e8)]).reset_index(drop=True); pr["ls"] = pr.sym.str.replace("-", ".", regex=False); pr = pr[pr.d.isin(m.d.unique())]
s = pr[~(pr.plow <= -.10)]; pr["us"] = s.groupby("d").pu.rank(method="first"); pr["vs"] = pr.groupby("d").pu.rank(method="first", ascending=False)
e = m[["d", "ls"]].drop_duplicates().merge(pr, on=["d", "ls"]).reset_index(drop=True); e["i"] = e.index; m = m.merge(e[["d", "ls", "i"]], on=["d", "ls"]); N = len(e); A = {}
for c in ("open", "close"): a = np.full((N, 81), np.nan, "float32"); a[m.i.values, m.k.values] = m[c].values; A[c] = a
e["first"] = 10 + (~np.isnan(A["open"][:, 10:])).argmax(1); C = pd.DataFrame(A["close"]).ffill(axis=1).values; r = np.arange(N); op = A["open"][r, e["first"]]; e["lo"] = op; q = op / e.o.values; e["sc"] = np.where(np.abs(q - 1) < .02, 1, q); yo = e.o.values * e.sc.values
e["pm"] = C[:, 7] / yo; e["pm5"] = C[:, 5] / yo
f = np.load(D / "fut.npz"); ix = pd.Series(range(len(f["ES_d"])), index=pd.to_datetime(f["ES_d"])).reindex(e.d).values; ok = ~np.isnan(ix); ii = np.nan_to_num(ix).astype(int)
for t in (10, 11, 12, 14, 19, 24, 39, 54, 69, 79): e[f"r{t}"] = C[:, t] / yo - 1; e[f"q{t}"] = np.where(ok, f["NQ_c"][ii, t] / f["NQ_o"][ii, 10] - 1, np.nan); e[f"n{t}"] = np.where(ok, f["ES_c"][ii, t] / f["ES_o"][ii, 10] - 1, np.nan)
e = e[(e["first"] <= 12)]; e.to_parquet(D / "ev2.parquet")
if __name__ == "__main__":
    print("days", e.d.nunique(), "events", len(e)); g = lambda z: f"{z.mean() * 1e4:6.1f} t{z.mean() / z.std() * len(z) ** .5:5.1f} SR{z.mean() / z.std() * 252 ** .5:5.1f}"
    for k in (3, 5, 7):
        print(f"\nk={k}: exit | short gross vs ES | long gross vs ES | long+short gross ($1 each) | net (5 bps auction + 10 bps exit a leg)")
        for t in (11, 14, 19, 24, 39, 54, 69, 79, "c"):
            x = e.c / e.o - 1 if t == "c" else e[f"r{t}"].clip(-.4, .4); h = e.sday if t == "c" else e[f"n{t}"]
            S = -(x - h)[e.us <= k].groupby(e.d).mean(); L = (x - h)[e.vs <= k].groupby(e.d).mean(); B = (-x[e.us <= k].groupby(e.d).mean() + x[e.vs <= k].groupby(e.d).mean()).dropna(); print(f"{t if t == 'c' else str((561 + t) // 60) + ':' + format((561 + t) % 60, '02d'):>5} | {g(S)} | {g(L)} | {g(B)} | {g(B - (.002 if t == 'c' else .003))}")
    y = e.d.dt.year; x = e.r39 - e.n39; print("\n10:00 exit, k=7, bps by year: short", (-x[e.us <= 7]).groupby(y).mean().mul(1e4).round(0).tolist(), "long", x[e.vs <= 7].groupby(y).mean().mul(1e4).round(0).tolist(), "days", e.groupby(y).d.nunique().tolist())
    j = (e.us <= 7) | (e.vs <= 7); print("pre-market print by 09:27 exists", e.pm[j].notna().mean().round(2), "open/pm-1 bps mean short", ((1 / e.pm - 1)[e.us <= 7].clip(-.05, .05).mean() * 1e4).round(1), "long", ((1 / e.pm - 1)[e.vs <= 7].clip(-.05, .05).mean() * 1e4).round(1))
