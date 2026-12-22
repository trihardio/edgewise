import pandas as pd, numpy as np, ix
from ix_ann_map import x
from ix_audit import audits
m = ix.load(); D = m["C"].index; C = m["C"]; q = x[x["T"].str.contains("rencana penyampaian laporan keuangan")].sort_values("t"); q = q[~(q.groupby("code").t.diff() < pd.Timedelta("90D"))]
s = ix.study(m, q, ks=(20, 60), minval=1e9); s = s[s.fill].copy(); hi = (C / C.rolling(250, min_periods=60).max()); vol = m["ret"].rolling(60, min_periods=20).std(); idx = (1 + m["mkt"]).cumprod(); g = idx > idx.rolling(100).mean(); ma = C / C.rolling(100, min_periods=40).mean() - 1
j = [C.columns.get_loc(c) for c in s.code]; k = s.i.values - 1; s["hi"] = hi.values[k, j]; s["vol"] = vol.values[k, j]; s["ma"] = ma.values[k, j]; s["gate"] = g.values[k]; s["mcap"] = (m["close"].ffill() * m["listed"].ffill()).values[k, j]; s["px"] = m["close"].ffill().values[k, j]
a = audits(); pa = {c: d.fs.values for c, d in a.groupby("code")}; s["habit"] = [any((r.t - pd.Timedelta("430D") < z) and (z < r.t - pd.Timedelta("100D")) for z in pd.to_datetime(pa.get(r.code, []))) for r in s.itertuples()]
s["x20"], s["x60"] = (s.r20 - s.m20).clip(-1, 3), (s.r60 - s.m60).clip(-1, 3); s["h1"] = s.d < "2025-04-01"
def show(n, w): z = s[w]; a, b = z[z.h1], z[~z.h1]; print(f"{n:26s} n{len(z):4d} r20 {z.r20.mean()*100:+.1f} r60 {z.r60.mean()*100:+.1f} x60 {z.x60.mean()*100:+.1f} med {z.x60.median()*100:+.1f} | x60 first half {a.x60.mean()*100:+.1f} (n{len(a)}) second {b.x60.mean()*100:+.1f} (n{b.x60.notna().sum()})")
show("all", s.x20 > -9)
for f in ("pre20", "hi", "vol", "ma", "val", "mcap", "px"):
    t = s[f].quantile([1 / 3, 2 / 3]).values; show(f"{f} low <{t[0]:.3g}", s[f] <= t[0]); show(f"{f} mid", (s[f] > t[0]) & (s[f] <= t[1])); show(f"{f} high >{t[1]:.3g}", s[f] > t[1])
show("gate on", s.gate); show("gate off", ~s.gate); show("habit", s.habit); show("not habit", ~s.habit)
s.to_parquet(ix.H / "data/plan_feat.parquet")
