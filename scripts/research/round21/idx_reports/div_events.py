"""Dividend schedule notices (idx.id titles, 2023-07 on) with the amount that then went ex: buy the next open, sell at the last cum-date close, or hold on."""
import glob, pathlib, sys
import numpy as np, pandas as pd
sys.dont_write_bytecode = True
ME = pathlib.Path(__file__).resolve().parent; R = ME.parents[1]; NP = R / "round20/idx_improve/data/np"
idx = pd.DatetimeIndex(np.load(NP / "idx.npy")); cols = [c[4:] for c in np.load(NP / "cols.npy")]; J = {c: i for i, c in enumerate(cols)}; L = lambda n: np.load(NP / f"{n}.npy", mmap_mode="r"); T = len(idx)
z = np.load(R / "round19/review_ml_idx/data/panel.npz", allow_pickle=True); days = pd.DatetimeIndex(z["days"]); nm = {c: i for i, c in enumerate(z["names"])}; Dv = z["D"]
a, b = np.nonzero(np.nan_to_num(Dv) > 0); ex = pd.DataFrame({"code": z["names"][b], "ex": days[a], "amt": Dv[a, b]}); ex = ex[ex.ex >= "2023-07-01"]
d = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(R / "round19/events/data/idx_ann/*.parquet")))]); d["t"] = pd.to_datetime(d.TglPengumuman); s = (d.JudulPengumuman + " " + d.PerihalPengumuman.fillna("")).str.lower()
d = d[s.str.contains("divid") & ~s.str.contains("bukti iklan|koreksi|saham dividen")][["code", "t", "JudulPengumuman"]].sort_values("t")
O, C, R0, v = L("O"), L("C"), np.load(ME / "data/quoted.npy", mmap_mode="r"), L("v20"); ew = np.load(ME / "data/ew.npy"); rows = []
for e in ex.itertuples():
    if e.code not in J: continue
    j = J[e.code]; x = d[(d.code == e.code) & (d.t < e.ex) & (d.t > e.ex - pd.Timedelta("45D"))]
    if not len(x): continue
    t = idx.searchsorted(x.t.iloc[0].normalize(), side="right") - 1; te = idx.searchsorted(e.ex)
    if te - t < 3 or te + 20 >= T or not v[t, j] >= 1e9: continue
    o = O[t + 1, j]; f = lambda a: C[a, j] / o - 1 - (ew[a] / ew[t] - 1)
    rows.append((e.code, x.t.iloc[0], e.ex.year, te - t, e.amt, C[te - 1, j] / o - 1, f(te - 1), f(te), f(te + 20), C[t, j] / C[t - 10, j] - 1))
q = pd.DataFrame(rows, columns="code t yr n yld cum xcum xex x20 pre".split()); print(len(ex), len(q), "sessions to ex", q.n.median()); q["b"] = pd.cut(q.yld, [0, .01, .02, .04, .07, .12, 1])
print((100 * q.groupby("b")[["cum", "xcum", "xex", "x20", "pre"]].mean()).round(2).assign(n=q.groupby("b").size())); print((100 * q[q.yld > .04].groupby("yr")[["cum", "xcum", "xex", "x20"]].mean()).round(2).assign(n=q[q.yld > .04].groupby("yr").size()))
