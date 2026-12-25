"""The final form on the universe with vanished names."""
import auc5, auc7; from auc5 import *
auc5.P = auc7.P = P = pd.read_parquet(D / "dead_picks.parquet"); days = ALL[ALL >= "2015"]; FL = 1000 / 37_000; O, T = [], {}
for i in range(5):
    x, _ = auc7.make(f"own{i}"); O.append(x); z = x[x.w >= FL]; a, b = (account(z, z.w.to_numpy(), days, 37_000., m) for m in (1., 2.)); e = (z.w * z.side * z.e).to_numpy(); o = np.argsort(e)[:4]; T[i] = (a.ret, b.ret)
    print(f"own{i}", st(a.ret), "| 2x", st(b.ret), "| since 2022", st(a.ret, "2022"), "2x", st(b.ret, "2022"), "| names", round(a.n.mean() / 2, 1), "gross", round((a.L + a.S).mean(), 2), "most", round((a.L + a.S).max(), 2), "|", yrs(a.ret), "| worst", [(str(d)[:10], s, round(100 * v, 1)) for d, s, v in zip(z.d.iloc[o], z.sym.iloc[o], e[o])], flush=True)
f = lambda k, s: round(np.mean([sh(v[k][s:]) for v in T.values()]), 2); print("five draws Sharpe", f(0, "2015"), "2x", f(1, "2015"), "since 2022", f(0, "2022"), f(1, "2022"), "a year", round(np.mean([100 * ((1 + v[0]).prod() ** (252 / len(v[0])) - 1) for v in T.values()]), 1), round(np.mean([100 * ((1 + v[1]).prod() ** (252 / len(v[1])) - 1) for v in T.values()]), 1)); pd.concat(O).to_parquet(D / "roll_dead.parquet")
