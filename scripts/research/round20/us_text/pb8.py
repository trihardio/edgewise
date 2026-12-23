"""Tail books at the calibrated borrow fee (fee3): worst share of the 21-session ranking, names above a fee ceiling skipped. Adds to data/books3.npz; c2| = double costs and borrow."""
from pbook import *
from allbooks import fee2
import sys
g = pd.read_parquet(W / "grid.parquet"); FE = fee2(); fee = FE[g.t.values, g.j.values]; rk = lambda s: pd.Series(s).groupby(g.t.values).rank(pct=True).values; f = W / "books3.npz"; Z = dict(np.load(f)) if f.exists() else {}
def score(nm): return sum(rk(np.load(W / f"s_{n}.npy")) for n in nm.split("+"))
if __name__ == "__main__":
    for nm in sys.argv[1:]:
        s = score(nm)
        for sh in (.01, .02, .04):
            for fc in (.03, .10, 9.):
                w = lists(g, s, sh, 2 * sh, -1, ok=fee < fc)
                for lab, kw in (("", {}), ("c2|", dict(cost=2., borrow=2.))):
                    S = run(w, -1, cap=.05, fee=FE, **kw); r = np.full(T, np.nan); r[S["t"]] = S["ret"]; Z[f"{lab}{nm}|{sh}|{fc}"] = r
                    if not lab: l = stats(S["ret"], S["t"], f"{nm}|{sh}|{fc}")[0] + f"| n {S['n'].mean():.0f} b {S['borrow'].mean() * 25200:.1f}%"
                    else: print(l, "c2 %.1f" % stats(S["ret"], S["t"])[1]["cagr"], flush=True)
        np.savez(f, **Z)
