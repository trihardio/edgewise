"""Team & Fund Exit repaired: '#' fix, units held as in a real account, a stop at 50% (30% and 100% beside it). Rolling chain, 2x costs, luck checks, corrected daily returns."""
from r6_team import *

A, B = (prep(pd.read_parquet(H / f"data/{n}.parquet")) for n in ("lab_events", "lab_events_hash_fixed"))
for n, X in () if len(sys.argv) > 1 else (("lab list", A), ("lab list, # fixed", B)):
    for stop in (None, .3, .5, 1.0):
        if n == "lab list" and stop in (.3, 1.0):
            continue
        c, p, V = chain(X, stop=stop)
        print(n, "stop", stop, "chain", stat(c), "leaders", [x[0] for x in p])
        if n != "lab list" and stop == .5:
            c.rename("ret").rename_axis("date").to_csv(H / "returns_team_fund_exit_corrected.csv")
            best = c.groupby(c.index.year).apply(lambda x: (1 + x).prod()).idxmax()
            print("   without", best, stat(c[c.index.year != best])["cagr"], "| versions above zero", int(((1 + V).prod() > 1).sum()), "of", V.shape[1], "| October to December 2026 %.1f%%, December %.1f%%" % tuple(100 * ((1 + c[a:]).prod() - 1) for a in ("2026-10", "2026-12")))
            w = (1 + c).resample("W").prod() - 1
            print("   weekly t %.2f" % (w.mean() / w.std() * len(w) ** .5))
            print("   2x costs", stat(chain(X, .003, .0014, stop=stop)[0]))
T = B[B.team]
h, _ = run(T, (42, 84), stop=.5)
s = daily(h, "2022-12-01")
s.rename("ret").rename_axis("date").to_csv(H / "returns_team_fund_exit_simple_corrected.csv")
print("simple form, stop 50%", stat(s), "| 2x", stat(daily(run(T, (42, 84), cost=.003, cheap=.0014, stop=.5)[0], "2022-12-01")), "| a day late", stat(daily(run(T, (42, 84), late=6, stop=.5)[0], "2022-12-01")))
rng = np.random.default_rng(5)
R = {"moved dates": [], "look-alike coin": [], "other sell posts": []}
rest = B[~B.team]
sc = lambda E: (lambda d: d.mean() / d.std() * 365 ** .5)(daily(run(E, (42, 84), stop=.5)[0], "2022-12-01"))
for _ in range(60):
    x = T.assign(t=T.t + pd.to_timedelta((rng.uniform(-45, 45, len(T)) * 86400).astype(int), unit="s"))
    x["t"] = x.t.astype("datetime64[us]")
    R["moved dates"].append(sc(prep(x)))
    k = [int(rng.choice([a for a, _ in hedge(i, j, "like")])) for i, j in zip(T.i, T.j)]
    R["look-alike coin"].append(sc(T.assign(j=k, coin=[C[a] for a in k])))
    R["other sell posts"].append(sc(rest.sample(min(len(T), len(rest)), random_state=int(rng.integers(1e9))).sort_values("t")))
g = sc(T)
for k, v in R.items():
    print("luck,", k, "Sharpe %.2f sd %.2f, as good %.3f (real %.2f)" % (np.mean(v), np.std(v), np.mean(np.array(v) >= g), g))
