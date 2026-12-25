"""NYSE twin of auc7 + the $1,000 floor: own choice each January, and the versions that Nasdaq chose (no choice made on NYSE data at all)."""
import auc5, auc7; from auc5 import *
NQ = {f"own{i}": auc7.make(f"own{i}")[1] for i in range(5)}; auc5.P = auc7.P = P = pd.read_parquet(D / "nyse_picks.parquet"); days = ALL[ALL >= "2015"]; FL = 1000 / 37_000; T = {}
for i in range(5):
    s = f"own{i}"; x, _ = auc7.make(s); y = P[P.src == s].copy(); yr = y.d.dt.year.to_numpy(); w = np.zeros(len(y))
    for k, vs in NQ[s].items(): m = yr == k; w[m] = sum(auc7.wg(y[m], v) for v in vs) / len(vs)
    for n, z in (("own January choice", x), ("Nasdaq's choice", y.assign(w=w))):
        z = z[z.w >= FL]; a, b = (account(z, z.w.to_numpy(), days, 37_000., m) for m in (1., 2.)); T.setdefault(n, []).append((a.ret, b.ret)); print(s, n, st(a.ret), "| 2x", st(b.ret), "| since 2022", st(a.ret, "2022"), "| names", round(a.n.mean() / 2, 1), "gross", round((a.L + a.S).mean(), 2), "|", yrs(a.ret), flush=True)
for n, v in T.items(): print(n, "five draws Sharpe", round(np.mean([sh(a) for a, _ in v]), 2), "2x", round(np.mean([sh(b) for _, b in v]), 2), "since 2022", round(np.mean([sh(a["2022":]) for a, _ in v]), 2))
