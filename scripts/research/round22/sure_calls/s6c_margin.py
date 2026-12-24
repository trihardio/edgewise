"""Where a true range could pay: how much margin the short leg of Small-Coin Carry needs. Round 20 parks a third of the coin's value. Same simulator, same pairs; every short on a venue is
taken at its high of the day at once against that venue's margin, a pair that breaks it is closed at a loss. Margin picked each January by the years before, against a third."""
from s6b_book import *

if __name__ == "__main__":
    A = arrays("books")
    tb = E.tbill()
    T = pd.Series(tb, IDX)
    pred = E.lay(A, E.simple(("bn", "by", "hl"), 14))
    for slots in (10, 20):
        for k in (1., 2.):
            X = {}
            for rho in (.5, 1 / 3, .25, .2, .15, .1, .07):
                A["rho"], A["cap"] = rho, np.full(len(A["coin"]), 1 + rho)
                x, dep, fo = E.run(A, pred, tb, "2020-03-01", "2026-12-21", slots=slots, hold=20, leave=.5, swap=.02, gu=.05, k=k)
                X[rho] = x["2020-06-01":"2026-12-20"]
                y = x["2021":"2026-12-20"]
                yy = (1 + y).groupby(y.index.year).prod() - 1
                c = (1 + y).cumprod()
                print(f"slots {slots} margin {rho:.2f} costs {k:.0f}x {100 * (c.iloc[-1] ** (365 / len(y)) - 1):5.1f}% a year, Sharpe over bills {(y - T.reindex(y.index)).mean() / y.std() * 365 ** .5:5.2f}, fall {100 * (c / c.cummax() - 1).min():.1f}, forced closes {fo} | " + " ".join(f"{i % 100}:{100 * v:.1f}" for i, v in yy.items()), flush=True)
            r = []
            for yr in range(2021, 2027):
                b = max(X, key=lambda q: X[q][: f"{yr - 1}-12-31"].sum())
                r.append(X[b][str(yr)])
                print(yr, round(b, 2), end=" ")
            r, o = pd.concat(r), X[1 / 3]["2021":]
            g = lambda s: 100 * ((1 + s).prod() ** (365 / len(s)) - 1)
            print(f"\n  chain {g(r):.1f}% against a third {g(o):.1f}%, difference by year", (100 * ((1 + r).groupby(r.index.year).prod() - (1 + o).groupby(o.index.year).prod())).round(1).to_dict())
