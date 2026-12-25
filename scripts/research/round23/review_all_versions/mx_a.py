from mx import *
V = base(files); print(len(files), "bags", idx[-1].date()); P, T = yearly(V); print("yearly picks", P)
P2, _ = yearly(V, k=2.)
show = lambda n, f: print(f"{n:28}", stats(f.ret), "turn", round(f.turn.mean(), 3), "orders", round(f.orders.mean()), flush=True)
L, N = acct(V, P), acct(V, THREE); show("live pick", L); show("three bands", N)
show("live 2x", acct(V, P2, k=2.)); show("live 2x, picked at 1x", acct(V, P, k=2.)); show("three 2x", acct(V, THREE, k=2.))
show("live late", acct(V, P, lag=2)); show("three late", acct(V, THREE, lag=2))
A = acct(V, ALL); show("all 14", A); show("all 14 2x", acct(V, ALL, k=2.))
show("smooth 1, three bands", acct(V, [(1, b, 0) for b in (.001, .002, .004)])); show("smooth 1, three bands 2x", acct(V, [(1, b, 0) for b in (.001, .002, .004)], k=2.))
for s in ALL: print("  ", s, stats(T[s]))
for n, X in (("three", N), ("all 14", A)):
    d = X.ret - L.ret; print(n, "minus live a year", round(d.mean() * 36500, 2), "weekly t", weekly_t(d), "boot", boot(d), "by year", (d.groupby(d.index.year).sum() * 100).round(1).to_dict())
print("single bags, three minus live (picks redone per bag):")
for f in files:
    v = base([f]); p, _ = yearly(v); d = acct(v, THREE).ret - acct(v, p).ret; print("  ", Path(f).stem, round(d.mean() * 36500, 2), flush=True)
lab = pd.read_csv(ROOT / "scripts/research/round23/all_versions/returns_miner_all_three_bands.csv", index_col=0, parse_dates=True).iloc[:, 0]; lab.index = lab.index.tz_localize("UTC") if lab.index.tz is None else lab.index
q = N.ret.reindex(lab.index); print("against the lab: corr", round(q.corr(lab), 4), "sum", round(q.sum() * 100, 1), round(lab.sum() * 100, 1), lab.index[0].date(), lab.index[-1].date())
pd.DataFrame({"live": L.ret, "three": N.ret, "all14": A.ret}).to_csv(HERE / "data/mx_a.csv")
