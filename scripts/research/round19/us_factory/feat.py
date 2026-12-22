"""One row per issuer and publication evening, with facts known that evening, and the achievable entry -> data/fe.parquet
Entry: Yahoo names at the next open; SEC-priced names at the first printed close within 3 sessions. Trade returns for holds of 2..20 sessions from that fill."""
from lib import *
e = pd.read_parquet(D / "ev.parquet"); e["y"] = yr[e.k]; e = e[(e.p >= 1) & (e.trd60 > .3)].sort_values(["j", "k", "kd"])
last = {}; fresh = []   # sessions since this insider last bought this stock
for i, j, k in zip(e.ins, e.j, e.k): fresh.append(k - last.get((i, j), -999)); last[(i, j)] = k
e["fresh"] = np.minimum(fresh, 999); e["lagd"] = (pd.to_datetime(e.kd).dt.tz_localize(None) - pd.to_datetime(e.ed1)).dt.days.clip(0, 60); e["ceo"] = e.role.fillna("").str.contains("CEO|CFO"); et = e.kd.dt.tz_convert("America/New_York"); e["hr"] = et.dt.hour
g = e.groupby(["j", "k"]); f = g.agg(p=("p", "last"), mc=("mc", "last"), nins=("nins", "max"), nod=("nod", "max"), noff=("noff", "max"), val30=("val30", "max"), vday=("val", "sum"), maxv=("maxv", "max"), gap=("gap", "min"), m21=("m21", "last"), m126=("m126", "last"), m252=("m252", "last"), fresh=("fresh", "max"), lagd=("lagd", "min"), hc=("hc", "max"), ceo=("ceo", "max"), ten=("ten", "min"), hr=("hr", "max"), trd60=("trd60", "last"), routine=("routine", "min"), y=("y", "last")).reset_index()
v20 = np.full(len(f), np.nan); sd = np.full(len(f), np.nan); ent = np.full(len(f), -1); isopen = np.zeros(len(f), bool)
for n, (j, k) in enumerate(zip(f.j, f.k)):
    a = max(0, k - 20); x = DV[a:k, j]; v20[n] = np.nanmedian(x) if np.isfinite(x).any() else np.nan; r = R[max(0, k - 60):k, j]; sd[n] = r[r != 0].std() if (r != 0).sum() > 10 else np.nan
    if SRC[j] and np.isfinite(O[k, j]) and .5 < O[k, j] < 2 and DV[k, j] > 0: ent[n] = k; isopen[n] = True
    else:
        q = np.flatnonzero(np.isfinite(P[k:k + 4, j]) & (k + np.arange(len(P[k:k + 4, j])) <= LAST[j])); ent[n] = k + q[0] if len(q) else -1
f["dv20"], f["sd60"], f["ent"], f["isopen"] = v20, sd, ent, isopen; f = f[f.ent >= 0].reset_index(drop=True)
RT = terminal(R); IW = etf("IWM"); cI = np.r_[0, np.cumsum(np.log1p(IW))]
for h in (2, 3, 5, 7, 10, 15, 20):
    out = np.full(len(f), np.nan); ex = np.full(len(f), -1)
    for n, (j, k, o) in enumerate(zip(f.j, f.ent, f.isopen)):
        x = k + h
        if x >= T: continue
        while x < T - 1 and not np.isfinite(P[x, j]) and x <= LAST[j]: x += 1   # sell only where a price printed
        g0 = 1 / O[k, j] if o else 1.0; out[n] = g0 * np.prod(1 + RT[k + 1:x + 1, j].astype("f8")) - 1; ex[n] = x
    f[f"t{h}"] = out; f[f"x{h}"] = ex; s = f.ent.values - f.isopen.values   # index over the same sessions (from the prior close when we buy the open: conservative either way)
    f[f"a{h}"] = out - np.where(ex >= 0, np.exp(cI[np.maximum(ex, 0) + 1] - cI[s + 1]) - 1, np.nan)
f.to_parquet(D / "fe.parquet"); print(len(f), f.isopen.mean()); b = f[(f.nod >= 3) & (f.val30 > 25e4) & (f.mc < 1e9) & (f.p >= 2)]
print(b.groupby("isopen")[["a2", "a5", "a10", "a20"]].mean().mul(100).round(2)); print(b.groupby("y").a5.agg(["size", "mean", "median"]).round(4).T.to_string())
print(b.sort_values("a5").tail(12)[["k", "j", "p", "mc", "a5", "isopen"]].assign(d=lambda x: days[x.k], c=lambda x: ciks[x.j]).to_string())
