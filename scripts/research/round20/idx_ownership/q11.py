"""Is the foreign-custodian share special, or would any holder type have done? Every KSEI type's level + momentum inside the first 15 sessions, both eras; and the size of the holding against size of the company."""
import numpy as np, pandas as pd, panel, lib, ksig
from final_quarter import era, W
rows = []
for old in (True, False):
    m, mv, gate, S = era(old); st = "2010-12-20" if old else "2020-12-29"; days = m["C"].index; C = m["C"]; u = (m["val20"] >= mv) & m["traded"]; r = lambda s: s.where(u).rank(axis=1, pct=True); g = gate(0); M = S["mom"]; run = lambda nm, s: lib.run(m, s, f"q11 {'old' if old else 'new'} {nm}", rows, n=10, every=400, start=st, minval=mv, gate=g)
    ho = lambda w: r(ksig.at(w, days).reindex(days).ffill(limit=45).reindex(columns=C.columns))
    for k in ksig.G: run(k, ho(W[k]) + M)
    run("mom", M); run("not retail", -ho(W["LID"]) + M); z = lambda s: s - np.nan; liq = r(m["val20"]); fb = ho(W["FIB"])
    run("forbank beyond size", r(fb - liq) + M); run("forbank x mom", fb * M); run("calm + mom", r(-C.pct_change(fill_method=None).rolling(60).std()) + M); run("forbank change 3m + mom", ho(W["FIB"] - W["FIB"].shift(3)) + M)
d = pd.DataFrame(rows); d["era"] = d.name.str.split().str[1]; d["what"] = d.name.str.split(n=2).str[2]; p = d.pivot(index="what", columns="era", values=["cagr", "sh", "dd"]); p.columns = ["_".join(c) for c in p.columns]; p["sum"] = p.sh_new.rank() + p.sh_old.rank(); print(p.sort_values("sum", ascending=False).round(2).to_string()); print("corr of the two eras", round(p.sh_new.corr(p.sh_old, method="spearman"), 2))
