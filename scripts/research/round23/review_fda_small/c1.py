from sim import *
L = pd.read_csv(LAB / "returns_drug_news_short.csv", parse_dates=["date"]).set_index("date").ret; print("lab", L.index[0].date(), L.index[-1].date(), len(L))
s = stat(L.values, int(np.searchsorted(days, L.index[0].to_datetime64().astype("datetime64[D]")))); print({k: (round(v, 2) if not isinstance(v, str) else v) for k, v in s.items()})
x = np.load(ME / "data/r_w.npz"); m = pd.Series(x["r"], pd.to_datetime(days[int(x["t0"]):])); J = pd.concat([L, m], axis=1, keys=["lab", "me"]).dropna(); print("daily correlation", J.corr().iloc[0, 1].round(3)); q = J[J.index >= "2012"]; print("same days 2012 on, a year:", {c: (stat(q[c].values, int(np.searchsorted(days, q.index[0].to_datetime64().astype('datetime64[D]'))))["cagr"]).round(2) for c in q})
# events: theirs against mine
gd = pd.read_parquet(LAB / "data/e_gd_use.parquet"); g = pd.read_parquet(ME / "data/evA.parquet"); my = g[g.clean & (g.gap <= -.1) & (g.op >= 1) & (g.p0 >= 1) & g.mc.between(2e7, 2e9) & (g.dv >= 3e5)]
it = gd["items"].fillna(""); th = gd[(it.str.contains("8.01|7.01")) & ~it.str.contains(r"2\.02|1\.01|3\.02") & (gd.gap <= -.1)]; a, b = set(zip(my.j, my.k)), set(zip(th.j, th.k)); print("theirs", len(b), "mine", len(a), "both", len(a & b)); 
M = my.merge(gd[["j", "k", "gap", "op", "fee", "hs0", "p", "mc", "dv"]], on=["j", "k"], suffixes=("", "_l")); print("gap diff", (M.gap - M.gap_l).abs().describe().round(5).to_dict()); print("half spread mine", spread(M).mean(), "theirs", M.hs0.mean(), "fee", M.fee.mean(), M.fee_l.mean())
o = my[[t not in b for t in zip(my.j, my.k)]]; print("mine only by year", o.yr.value_counts().sort_index().to_dict() if "yr" in o else len(o)); print(o[["j", "k", "et", "items", "p0", "gap", "dv", "fee"]].head(8).to_string())
# clock of 8-Ks: a time zone fault would show in the hours
K = pd.read_parquet(U / "k8.parquet", columns=["et"]); hr = K.et.dt.hour; y = K.et.dt.year; print(pd.crosstab(y // 4 * 4, pd.cut(hr, [-1, 5, 6, 7, 8, 9, 15, 16, 17, 21, 23]), normalize="index").round(3).to_string())
