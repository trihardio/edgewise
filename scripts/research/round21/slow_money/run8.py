"""The claimed versions: six slices of one sixth, decided 0, 3, 6, 9, 12 and 15 sessions after the month's end, evened out each January."""
import numpy as np
import pandas as pd
import eng
import run2 as R2
import run3 as R3
import run6 as R6
from eng import ME, basket, stats, years

OFF = (0, 3, 6, 9, 12, 15)
BASE = eng.month_ends


def sliced(T, sp, weights=False, **kw):
    o, P, W = [], T[0], []
    for off in OFF:
        R6.month_ends = lambda d, s, off=off: np.unique(np.minimum(BASE(d, s) + off, len(d) - 2))
        d, r, tn, w, dec, keys = R6.account(P, *T[1:5], (1.,), spread=sp, **kw)
        s = P.SPX.fillna(0).to_numpy()[-len(d):]
        x, p = eng.roll(d, r, s, first=T[5], top=1e-9)
        o.append(pd.Series(x, d))
        W.append(w[p[max(p)][0], -1])
    R6.month_ends = BASE
    z = pd.concat(o, axis=1).dropna()
    z = z[z.index.year >= T[5]]
    out = pd.Series(np.concatenate([basket(g.to_numpy().T) for _, g in z.groupby(z.index.year)]), z.index)
    return (out, np.mean(W, 0)) if weights else out


def shifted(T, sp, k):
    """The sliced account with its trend dial moved k months; the rule may still choose."""
    real = R6.features

    def f(*a, **q):
        v = real(*a, **q)
        v["trend"] = np.roll(v["trend"], k, 0)
        return v
    R6.features = f
    try:
        return sliced(T, sp)
    finally:
        R6.features = real


if __name__ == "__main__":
    I = R3.panel().loc["2000-01-01":]
    U = (R2.X, R6.UA, R6.SIDE, R6.USD_SETS, "1969-09-01", 1980)
    R = (I, R6.IA, R3.SIDEI, R6.IDR_SETS, "2001-02-01", 2006)
    I2 = I.copy()
    I2.loc[I2.index < "2020-01-01", "DIV"] -= .03 / 252
    for tag, T, sp, spans in (("dollar", U, .015, ((1980, 2026), (1980, 2003), (2004, 2026), (2015, 2026))), ("rupiah", R, .03, ((2006, 2026), (2006, 2015), (2016, 2026)))):
        base, w = sliced(T, sp, True)
        c, s = T[0].cash.reindex(base.index).to_numpy(), T[0].SPX.reindex(base.index).fillna(0).to_numpy()
        d = base.index
        R6.report(tag, d, base.to_numpy(), c, spans)
        for n, kw, P in (("2x costs", {"cost": 2.}, None), ("5% bitcoin by trend", {"btc": .05}, None)) + ((("basket -3%/y to 2019", {}, I2),) if tag == "rupiah" else ()):
            R6.report(f"{tag} {n}", d, sliced(T if P is None else (P, *T[1:]), sp, **kw).to_numpy(), c, spans)
        v = base.std() / s.std()
        R6.report("S&P", d, s, c, spans)
        R6.report("S&P at same swings", d, v * s + (1 - v) * c, c, spans)
        y = pd.DataFrame({"account": years(d, base.to_numpy()), "S&P": years(d, s)}).astype(float).round(1)
        print(y.T.to_string(line_width=200))
        b = y.account.idxmax()
        k = d.year != b
        R6.report(f"without {b}", d[k], base.to_numpy()[k], c[k], spans[:1])
        print("last weights", dict(zip(T[1], w.round(3))), "bills", round(1 - w.sum(), 3))
        base.rename_axis("date").to_frame("ret").to_csv(ME / f"returns_slow_{tag}.csv")
        if tag == "dollar":
            n = 680
            ks = np.random.default_rng(2).choice(np.arange(24, n - 24), 100, replace=False)
            z = pd.DataFrame([stats(shifted(T, sp, int(k)).to_numpy(), c) for k in ks])
            z2 = stats(base.to_numpy(), c)
            print("100 shifts 5/50/95%", z.quantile([.05, .5, .95]).round(2).to_dict("list"), "better on return/Sharpe/fall", (z.cagr > z2["cagr"]).mean(), (z.sharpe > z2["sharpe"]).mean(), (z.dd < z2["dd"]).mean())
            q = d.year >= 2004
