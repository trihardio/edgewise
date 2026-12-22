"""Company says it WILL file limited-review or audited interim accounts (needed before a rights issue, merger or takeover): buy next open."""
import pandas as pd, numpy as np, ix
from ix_ann_map import x
m = ix.load(); ks = (5, 10, 20, 40, 60, 90)
print(x[x["T"].str.contains("rencana penyampaian laporan keuangan")]["T"].str.replace(r"\d+", "#", regex=True).str[:140].value_counts().head(8).to_string())
q0 = x[x["T"].str.contains("rencana penyampaian laporan keuangan")]; 
sets = {"all": q0, "audit": q0[q0["T"].str.contains("audit")], "limited review": q0[q0["T"].str.contains("telaah|terbatas")], "first in 90d": q0.sort_values("t")[lambda d: ~(d.groupby("code").t.diff() < pd.Timedelta("90D"))]}
for n, q in sets.items():
    q = q.sort_values("t"); q = q[~(q.groupby("code").t.diff() < pd.Timedelta("20D"))]
    for mv in (3e8, 1e9, 5e9): 
        s = ix.study(m, q, ks=ks, minval=mv); ix.show(f"{n} >{mv:.0e}", s, ks)
    if n == "all":
        s = ix.study(m, q, ks=ks, minval=1e9); s = s[s.fill]
        for k in (20, 60): e = s[f"r{k}"] - s[f"m{k}"]; print(k, "by quarter", (e * 100).groupby(s.d.dt.to_period("Q")).agg(["mean", "median", "count"]).round(1).to_csv(sep=" ").replace("\n", "; "))
        print("top20", s.nlargest(8, "r20")[["code", "d", "r20"]].to_csv(index=False, sep=" ").replace("\n", "; "))
