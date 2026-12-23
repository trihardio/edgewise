"""All short-book settings for a list of scores -> data/books.npz (daily returns), for the rolling choice."""
from pbook import *
import sys
g = pd.read_parquet(W / "grid.parquet"); FE = feemat(); fee = FE[g.t.values, g.j.values]; f = W / "books.npz"; Z = dict(np.load(f)) if f.exists() else {}
rk = lambda s: pd.Series(s).groupby(g.t.values).rank(pct=True).values
def score(nm): return sum(rk(np.load(W / f"s_{n}.npy")) for n in nm.split("+"))
if __name__ == "__main__":
    for nm in sys.argv[1:]:
        s = score(nm)
        for sh in (.01, .02, .04):
            for fc in (.1, .3, 9.):
                k = f"{nm}|{sh}|{fc}"
                if k in Z: continue
                S = run(lists(g, s, sh, 2 * sh, -1, ok=fee < fc), -1, cap=.05, fee=FE); r = np.full(T, np.nan); r[S["t"]] = S["ret"]; Z[k] = r; G = np.zeros(T); G[S["t"]] = S["gross"]; Z["g|" + k] = G; print(stats(S["ret"], S["t"], k)[0], f"| n {S['n'].mean():.0f} b {S['borrow'].mean() * 25200:.1f}%", flush=True)
        np.savez(f, **Z)
