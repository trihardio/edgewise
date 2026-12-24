"""Last checks: the day of the month, random fixed mixes against the rupiah account, bitcoin by cycle, by trend and held."""
import numpy as np
import pandas as pd
import eng
import run3 as R3
import run6 as R6
from eng import ME, sim, stats
from run2 import X

H = pd.to_datetime(["2016-07-09", "2020-05-11", "2024-04-20", "2028-04-15"])
WINS = ([(20, 15), (18, 18), (16, 18), (22, 15), (24, 12)], [(18, 18), (20, 15), (18, 15), (22, 12), (16, 18)], [(18, 18), (18, 15), (18, 12), (20, 15), (22, 12)])  # printed by btc.py


def cycle(days):
    """Share of the five learned windows that are in bitcoin on each day."""
    out = np.zeros(len(days))
    for a, b, w in zip(H[:-1], H[1:], WINS):
        k = (days >= a) & (days < b)
        m = (days[k] - a).days / (b - a).days * 48
        out[k] = np.mean([~((m >= s) & (m < s + n)) for s, n in w], axis=0)
    return out


if __name__ == "__main__":
    I = R3.panel().loc["2000-01-01":]
    U = (X, R6.UA, R6.SIDE, R6.USD_SETS, "1969-09-01", 1980)
    R = (I, R6.IA, R3.SIDEI, R6.IDR_SETS, "2001-02-01", 2006)
    base_me = eng.month_ends
    print("decision day moved after the month's end")
    for tag, T, sp in (("dollar", U, .015), ("rupiah", R, .03)):
        for off in (0, 3, 6, 9, 12, 15):
            R6.month_ends = lambda d, s, off=off: np.unique(np.minimum(base_me(d, s) + off, len(d) - 2))
            d, o, c, s = R6.chain(*T, None, spread=sp)
            q = d.year >= T[5]
            print(tag, off, {k: round(float(v), 2) for k, v in stats(o[q], c[q]).items()})
        R6.month_ends = base_me
    # random fixed mixes of the same assets, monthly, scaled to the account's own swings
    A = ["DIV", "SPX", "NDX", "GLD"]
    d, o, c, s = R6.chain(*R, None, spread=.03)
    q = d.year >= 2006
    real = stats(o[q], c[q])
    G = I.loc["2005-06-01":]
    dec = base_me(G.index, "2005-12-01")
    w = np.random.default_rng(3).dirichlet(np.ones(4), 1000)
    vol = np.sqrt(np.einsum("ij,jk,ik->i", w, np.cov(np.nan_to_num(G[A].to_numpy()).T) * 252, w)) * 100
    w = w * np.minimum(1, real["vol"] / vol)[:, None]
    r, _ = sim(np.repeat(w[:, None], len(dec), 1), dec, G[A].to_numpy(), G.cash.to_numpy(), np.array([R3.SIDEI[a] for a in A]), spread=.03)
    k = G.index.year >= 2006
    z = pd.DataFrame([stats(x[k], G.cash.to_numpy()[k]) for x in r])
    print("rupiah real", {a: round(float(b), 2) for a, b in real.items()}, "random mixes 5/50/95%", z.quantile([.05, .5, .95]).round(2).to_dict("list"),
          "better on return/Sharpe/fall", (z.cagr > real["cagr"]).mean(), (z.sharpe > real["sharpe"]).mean(), (z.dd < real["dd"]).mean())
    b = X.BTC.loc["2018-01-01":].fillna(0)
    print("10% bitcoin, 2018 on: replacing a tenth of each account from 2018, monthly")
    import run4 as R4
    from run2 import SETS  # noqa: F401
    for tag, T, sp, ret in (("dollar", U, .015, X.BTC), ("rupiah", R, .03, I.BTC)):
        d, o, c, s = R6.chain(*T, None, spread=sp)
        F = pd.DataFrame({"acc": o, "btc": ret.reindex(d).fillna(0).to_numpy(), "cash": c}, d).loc["2018-01-01":]
        dec = base_me(F.index, "2018-01-01")
        ex = np.log1p(T[0].BTC.fillna(0)).cumsum() - np.log1p(T[0].cash).cumsum()
        tr = (sum((ex > ex.shift(21 * m)).astype(float) for m in (3, 6, 9, 12)) / 4).reindex(F.index).to_numpy()[dec]
        cy = cycle(F.index[dec] + pd.Timedelta(days=1))
        for share in (.1, .2):
            for n, dial in (("none", 0 * tr), ("held", 0 * tr + 1), ("trend", tr), ("cycle", cy), ("cycle x trend", cy * tr)):
                W = np.stack([np.full(len(dec), 1 - share if n != "none" else 1.), share * dial], 1)[None]
                x = sim(W, dec, F[["acc", "btc"]].to_numpy(), F.cash.to_numpy(), np.array([.0005, .0035]))[0][0][dec[0] + 2:]
                print(tag, share, n.ljust(14), {a: round(float(v), 2) for a, v in stats(x, F.cash.to_numpy()[dec[0] + 2:]).items()})
        print(tag, "S&P", {a: round(float(v), 2) for a, v in stats(T[0].SPX.reindex(F.index).fillna(0).to_numpy()[dec[0] + 2:], F.cash.to_numpy()[dec[0] + 2:]).items()})
    # bitcoin alone, three cycles: the learned windows against trend and against random windows of the same length each cycle
    L = pd.read_parquet(ME / "data/btc_long.parquet").r
    bill = (X.cash * 252 / 365).reindex(L.index, method="ffill").fillna(0).to_numpy()
    lg = np.log1p(L).cumsum()
    cost = lambda p, k=1.: p * L.to_numpy() + (1 - p) * bill - np.abs(np.diff(np.r_[0, p])) * .0012 * k
    sh = lambda p: np.r_[0, np.asarray(p, float)[:-1]]
    q = L.index >= H[0]
    t = sum((lg > lg.shift(30 * m)).astype(float) for m in (3, 6, 9, 12)) / 4
    cyc = cycle(L.index)
    y = L.index.year
    for n, x in (("held", cost(np.ones(len(L)))), ("trend daily", cost(sh(t))), ("cycle", cost(sh(cyc))), ("cycle 2x costs", cost(sh(cyc), 2)), ("cycle x trend", cost(sh(cyc * t)))):
        f = lambda m: {a: round(float(v), 2) for a, v in stats(x[m], bill[m], 365).items()}
        print("BTC", n.ljust(14), "all", f(q), "from 2020-05", f(L.index >= H[1]), "without 2017", f(q & (y != 2017)))
    rng, real = np.random.default_rng(5), stats(cost(sh(cyc))[q], bill[q], 365)
    z = []
    for _ in range(1000):
        p = np.ones(len(L))
        for a, b in zip(H[:-1], H[1:]):
            u, n = rng.uniform(0, 33), rng.choice([12, 15, 18])
            m = np.asarray((L.index - a).days) / (b - a).days * 48
            p[(m >= u) & (m < u + n)] = 0
        z.append(stats(cost(sh(p))[q], bill[q], 365))
    z = pd.DataFrame(z)
    print("random windows, 1000: better on return / Sharpe / fall", (z.cagr > real["cagr"]).mean(), (z.sharpe > real["sharpe"]).mean(), (z.dd < real["dd"]).mean(), "median return", round(z.cagr.median(), 1))
    print("in bitcoin now:", cyc[-1], "next steps", [(str((H[2] + (H[3] - H[2]) * (s + n) / 48).date())) for s, n in WINS[2]])
    pd.DataFrame({"date": L.index[q], "ret": cost(sh(cyc))[q]}).to_csv(ME / "returns_btc_cycle.csv", index=False)
