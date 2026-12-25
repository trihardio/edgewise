"""Opening Auction Pairs on free margin: version sets, margin rates, account sizes."""
from over import *
import auc2
P = pd.read_parquet(D / "auc_picks.parquet"); days = pd.DatetimeIndex(np.sort(P.d.unique())); P = P[P.d >= "2015"]; days = days[days >= "2015-01-01"]
def picks(src): return P[P.src == src]
def five(x): return np.where(x.rk.to_numpy() <= 5, sum(((x.side * x.x0).to_numpy() > g) for g in auc2.G) / 60, 0)
def book(src, wf, rate=.5, us=.37 * 100_000, most=1., fixed=None):
    def f(R, cap, fc, fu):
        s = (free(R, cap, fc, fu) / rate).clip(0, most).reindex(days, method="ffill") if fixed is None else pd.Series(fixed, days); z = []
        for m in (1., 2.):
            q = 0
            for sr in src: x = picks(sr); q = q + auc2.account(x, wf(x) / len(src), days, np.maximum(us * s.reindex(x.d).to_numpy(), 1.) / 1., m).ret * s
            z.append(q)
        print(f"      size middle {s['2022':].median():.2f} mean {s['2022':].mean():.2f} none on {100 * (s['2022':] < .1).mean():.0f}% of days | alone {auc2.st(z[0])} since 2022 {auc2.st(z[0], '2022')}, 2x {auc2.st(z[1])}"); return z[0], z[1], .5
    return f
if __name__ == "__main__":
    W = world(0); rows = []; A = ("steady", "aggressive")
    B_ = {"own 18 versions": book(["own1"], auc2.weights), "own 5 a side": book(["own1"], five), "own 5 a side, draw 4": book(["own4"], five), "own 5 a side, margin 30%": book(["own1"], five, .3), "own 5 a side, margin 100%": book(["own1"], five, 1.), "own 5 a side, US money $100,000": book(["own1"], five, us=1e5), "own and lab, 5 a side": book(["own1", "lab"], five)}
    show(W, A, B_, rows); pd.DataFrame(rows).to_csv(D / "o1.csv", index=False)
