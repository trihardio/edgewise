from tlib import *
from itertools import product
V = {}
for v in product((2, 2.5, 3, 4), (12, 24, 48, 72, 120), ("all", "hour5", "combo"), (0, 1), FIL):
    V[v] = sim(*v)["2020-02":]; log("thrust", " ".join(map(str, v)), V[v], True)
X_ = pd.DataFrame(V); X_.columns = [" ".join(map(str, v)) for v in V]; X_.to_parquet(D / "tg.parquet"); s = pd.DataFrame({c: stat(X_[c]) for c in X_}).T; K = pd.DataFrame(list(V), columns=["k", "H", "sel", "hedge", "fil"]); s = pd.concat([K, s.reset_index(drop=True)], axis=1)
for g in ("k", "H", "sel", "hedge", "fil"): print(s.groupby(g)[["yr", "sr", "dd"]].mean().round(2).T.to_string())
print("share positive", (s.yr > 0).mean()); s["years"] = [years(X_[c]) for c in X_]; print(s.sort_values("sr", ascending=False).head(12).round(2).to_string(index=False)); print(s[(s.sel == "hour5") & (s.hedge == 0) & (s.fil == "none")].round(2).to_string(index=False)[:1800])
