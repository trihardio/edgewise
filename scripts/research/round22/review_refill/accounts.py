"""Round 21's three accounts: their simulator keeps the books of one place at fixed parts every day without a trade (money between the places moves in January only).
Here each book keeps its own gains until January."""
import sys

sys.dont_write_bytecode = True
from common import *

sys.path.insert(0, str(RS / "round21/portfolio"))
import mix21 as Q

M = Q.M
R = pd.read_parquet(RS / "round21/portfolio/data/R.parquet")
SIX = ["flowv", "leanv", "vote", "nthree", "engineA", "fasth"]


def account(menu, cap, fc, fu, how):
    out, prev, tot, turn = [], None, 1., []
    for y in range(2022, 2027):
        w, m = M.alloc(R, y, menu, cap, fc, fu, 50000, "E")
        a, b = f"{y}-01-01", min(pd.Timestamp(f"{y}-12-31"), pd.Timestamp(M.END))
        X, pl = R.loc[a:b, w.index].fillna(0), M.PL[w.index]
        P = pd.DataFrame(0., X.index, M.PLACES)
        for p in M.PLACES:
            k = (pl == p).to_numpy()
            if m[p] <= 0:
                continue
            u, x = (w[k] / m[p]).to_numpy(), X.loc[:, k].to_numpy()
            extra = (fu - 1) * M.FIN / 365 if p == "us" else 0.
            if how == "free":
                r = x @ u - extra
            elif how == "month":                               # back to the wished parts on the first of each month, the trades paid
                r, g = np.zeros(len(x)), np.zeros(len(u))
                fee = {"cr": .001, "id": .005, "us": .001}[p]
                for _, i in pd.Series(np.arange(len(x)), X.index).groupby(X.index.to_period("M")):
                    i = i.to_numpy()
                    c = np.abs(u - g).sum() * fee if g.any() else 0.
                    h = np.cumprod(1 + x[i], 0) * u
                    v = 1 - c + (h - u).sum(1) - extra * np.arange(1, len(i) + 1)
                    r[i] = v / np.r_[1, v[:-1]] - 1
                    g = h[-1] / v[-1]
            else:
                v = 1 + ((np.cumprod(1 + x, 0) - 1) * u).sum(1) - extra * np.arange(1, len(x) + 1)
                r = v / np.r_[1, v[:-1]] - 1
            turn.append(np.abs(u * (x - (x @ u)[:, None])).sum(1).mean() * 365 * m[p])
            P[p] = r
        E = np.cumprod(1 + np.maximum(P.to_numpy(), -1), 0) * m.to_numpy()
        t = E.sum(1) + 1 - m.sum()
        if prev is not None:
            t = t * (1 - (abs(m.to_numpy() - prev) * [.001, .005, .001]).sum())
        out.append(pd.Series(tot * t, X.index))
        tot, prev = out[-1].iloc[-1], E[-1] / t[-1]
    x = pd.concat(out)
    account.turn = sum(turn) / 5
    return x.pct_change().fillna(x.iloc[0] - 1)


C35, C40 = Q.C35, Q.C40
for name, cap, fc, fu in (("steady", C35, 1., 1.), ("aggressive", C40, 2., 1.), ("moonshot", C40, 2.25, 1.5)):
    old = account(SIX, cap, fc, fu, "free")
    f = read(RS / f"round21/portfolio/returns_{name}.csv")
    print(name, "largest daily gap to the delivered account", float((old - f).abs().max()), "| trades between books a year, share of the account", round(account.turn, 1))
    show(f"{name}: books evened out daily for free (delivered)", f)
    show(f"{name}: every book keeps its gains until January", account(SIX, cap, fc, fu, "held"))
    show(f"{name}: evened out once a month, trades paid", account(SIX, cap, fc, fu, "month"))
