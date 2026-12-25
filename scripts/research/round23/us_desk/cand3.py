"""Filing Drift purchases at the opening since 2022 (score over .97, fresh), for auction ticks -> data/fetch_fd.parquet"""
from acct import *
YS = np.load(H.parents[1] / "round19/us_factory/data/meta.npz")["YS"]; ls = set(pd.read_parquet(H.parents[1] / "round22/ndx_stocks_in_play/data/pairs.parquet", columns=["symbol"]).symbol); k = np.flatnonzero((np.arange(len(I)) < KF) & np.isfinite(EO) & (AGE < 3) & (yr[I] >= 2022))
q = pd.DataFrame(dict(row=k, day=days[I[k]], ls=pd.Series(YS[NAME[k]].astype(str)).str.replace("-", ".", regex=False), eo=EO[k], hc=HC[k], sc=SC[k], mc=MC[k])); q = q[q.ls.isin(ls) & (q.day >= "2022-01-05")]; q["eve"] = False; q["et"] = q.day; print(len(q), (q.day >= "2026-03-01").sum()); q.to_parquet(H / "data/fetch_fd.parquet")
