from lad import *
d, l, r = net2(5, 48, 1, 1, top=100, tp=.8)
for day in ("2022-07-13", "2022-07-12", "2021-12-04"):
    k = np.searchsorted(days, pd.Timestamp(day, tz="UTC")); q = r[(r.t//96 == k)]; print(day, round(d[k]*100, 2), "fills", len(q), "mean", round(q.r.mean(), 4), "bars", {f"{t%96//4}:{t%4*15:02d}": n for t, n in q.t.value_counts().sort_index().items()}); print("   biggest", [(SYM[a.i], round(a.r, 3)) for a in q.reindex(q.r.abs().sort_values(ascending=False).index)[:6].itertuples()])
sys_ = r.groupby("t").agg(n=("i", "size"), r=("r", "mean")); print(sys_[sys_.n >= 40].assign(day=lambda x: [str(days[t//96])[:10] for t in x.index]).sort_values("r").iloc[[0, 1, 2, 3, -4, -3, -2, -1]].round(3).to_string())
big = r.reindex(r.r.sort_values(ascending=False).index)[:8]; print([(SYM[a.i], str(days[a.t//96])[:10], round(a.r, 2)) for a in big.itertuples()])
