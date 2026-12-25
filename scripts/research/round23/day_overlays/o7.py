"""Day picks on ALL US names: the Nasdaq-and-vanished book of o6.py plus the same book on today's NYSE and other names, one account, 4% of the US money a name, shorts bought back at +50% (filled at +87.5%), 8% kept free."""
import o6, auc5, auc7, final, o4, o2; from o6 import *
def nyse():
    OTH = set(pd.read_csv(H.parents[1] / "round22/ndx_stocks_in_play/data/otherlisted.txt", sep="|").iloc[:, 0].dropna()); P = pd.read_parquet(D / "nyse_picks.parquet"); P = P[P.sym.isin(OTH)].copy(); P["rk"] = P.groupby(["src", "d", "side"]).rk.rank(method="first").astype(int); auc5.P = auc7.P = P; return pd.concat([auc7.make(f"own{i}")[0] for i in range(5)])
if __name__ == "__main__":
    N_ = nyse(); base_ = o6.RD_; o6.RD_ = pd.concat([base_, N_]).drop_duplicates(["src", "d", "sym", "side"]); o6.hl = highs(); W = world(0); final.W = o4.W = W; final.rows = rows = []; final.prep = lambda s: honest(s); A = {0: [], 1: []}
    for i in range(5):
        x = honest(f"own{i}"); a, b = (account(x, x.w.to_numpy(), o2.days, 37_000., m) for m in (1., 2.)); A[0].append(a.ret); A[1].append(b.ret); a.ret.rename("ret").rename_axis("date").to_csv(D / f"allus_{i}_1x.csv"); print(f"own{i} alone {st(a.ret)} | 2x {st(b.ret)} | since 2022 {st(a.ret, '2022')}, 2x {st(b.ret, '2022')} | names {a.n.mean() / 2:.1f} gross {(a.L + a.S).mean():.2f} most {(a.L + a.S).max():.2f} worst {100 * a.ret.min():.1f} | {auc5.yrs(a.ret)}")
    f = lambda k, s: round(np.mean([auc5.sh(r[s:]) for r in A[k]]), 2); g = lambda k: round(np.mean([100 * ((1 + r).prod() ** (252 / len(r)) - 1) for r in A[k]]), 1); print("five draws: a year", g(0), "2x", g(1), "Sharpe", f(0, "2015"), f(1, "2015"), "since 2022", f(0, "2022"), f(1, "2022"))
    for a in ("steady", "aggressive"):
        b, _ = go(a, "finished account", (), cush=False)
        for i in range(5): _, o = go(a, f"all US draw {i}", ("day",), b, day=f"own{i}", night=None)
        go(a, "all US draw 1 and Fix Clock 3x", ("day", "fix"), b, day="own1", night=None)
        final.prep = lambda s: honest(s, stop=False); go(a, "all US draw 1 without buy-back", ("day",), b, day="own1", night=None); final.prep = lambda s: honest(s)
    pd.DataFrame(rows).to_csv(D / "o7.csv", index=False)
