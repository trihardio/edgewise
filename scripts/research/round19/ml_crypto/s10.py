"""Stage 10: why do trees earn Sharpe 4 on small coins when a line earns 1? Find the leak or the coins."""
from opt import *
P = Panel(); W = pd.read_parquet(ME / "data/wide.parquet")
rk = [c for c in W if c not in META and c[:2] not in ("L_", "M_") and c != "up14"]
P.uni = lambda top, *_: P.rank <= 300
L = W[W["rank"] > 100].reset_index(drop=True); imp = []
RF = dict(boosting="rf", num_leaves=16, feature_fraction=.1, min_data_in_leaf=1500)
v = roll(P, L, rk, 14, "volz", par=RF, rounds=200, imp=imp); L["v"] = v; L[["d", "s", "v"]].to_parquet(ME / "data/v10.parquet")
I = pd.concat(imp, axis=1); I = I / I.sum(); print("gain", I.mean(axis=1).sort_values(ascending=False).head(12).round(3).to_dict())
S = wide(P, L, v); T = lin(P, S, H=14); w = T.shift(1).fillna(0)
print("sr net", stat(pnl(P, T)["2022":])["sr"], "gross", stat(pnl(P, T, 0)["2022":])["sr"], "lag2", stat(pnl(P, T, lag=2)["2022":])["sr"], "lag15", stat(pnl(P, T, lag=15)["2022":])["sr"])
c = (w * P.net)["2022":]; pc, fc = (w * P.ret.fillna(0))["2022":].sum().sum(), (w * P.fp)["2022":].sum().sum(); print("price part", pc, "funding paid", fc)
print("long", c.where(w > 0).sum().sum(), "short", c.where(w < 0).sum().sum())
s = c.sum().sort_values(); print("n coins", (s != 0).sum(), "top5", s.tail(5).round(3).to_dict(), "worst5", s.head(5).round(3).to_dict(), "sum", s.sum(), "share of coins up", (s[s != 0] > 0).mean())
L["yr"] = P.idx.year.to_numpy()[L.d.to_numpy().astype(int)]
ok = L[L.v.notna() & L.y14.notna()]
print("ic", ok.groupby("yr").apply(lambda g: g.groupby("d").apply(lambda q: q.v.corr(q.y14, method="spearman")).mean()).round(3).to_dict())
q = ok.groupby("d").v.rank(pct=True); print("mean y14 by fifth of score", ok.y14.groupby((q * 5).clip(upper=4.999).astype(int)).agg(["mean", "median"]).round(4).to_dict())
last = P.c.notna().to_numpy()[-1]; print("share of names long by coin still alive at the end", w["2022":].clip(lower=0).sum()[last].sum() / w["2022":].clip(lower=0).sum().sum(), "short", w["2022":].clip(upper=0).sum()[last].sum() / w["2022":].clip(upper=0).sum().sum())
