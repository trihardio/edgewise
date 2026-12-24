"""SUPERSEDED by s2c_scare.py: `spx` in the panel is a daily return, not a level, so every comparison with the S&P below is wrong. The book's own returns are right.
The VIX-fund statement as a book: each session with a signal short 1/H of the account's allowance in UVXY (fixed shares, never resized), buy back H sessions later. All start days are in it by design.
Fill at the next day's value, 0.05% + 0.05% slippage a side, borrow 8% a year on the current size, idle money in bills. Against the S&P at the same swings."""
from core import *
from s2_decay import funds

if __name__ == "__main__":
    N = funds()
    q = pd.read_parquet(RS / "round21/index_options/data/panel.parquet", columns=["spx", "VIX", "VIX3M", "rf"])
    q.index = pd.to_datetime(q.index)
    q = q.reindex(N.index).ffill(limit=5)
    spx = q.spx.ffill().pct_change().fillna(0)
    rf = q.rf.ffill()
    rf = (rf / 100 / 252 if rf.median() > .02 else rf / 252 if rf.median() > .0005 else rf).fillna(0)
    print("bill rate used, % a year", round(100 * 252 * rf["2013":].mean(), 2))
    for f in ("UVXY", "VIXY"):
        p = N[f].ffill().to_numpy()
        print(f, "biggest days", {str(k.date()): round(100 * v) for k, v in N[f].pct_change().nlargest(4).items()})
        for nm, sig in (("always", q.VIX > 0), ("VIX over 25", q.VIX > 25), ("VIX over 20 and curve normal", (q.VIX > 20) & (q.VIX < .95 * q.VIX3M)), ("curve normal", q.VIX < .95 * q.VIX3M)):
            for H_ in (63, 126, 252):
                s = sig.to_numpy()
                eq, out, pos = 1., np.zeros(len(p)), []
                for t in range(1, len(p) - 1):
                    pl = 0.
                    if s[t - 1] and np.isfinite(p[t]):
                        w = eq * .5 / H_
                        pos.append((w, p[t], t))
                        pl -= w * .001
                    keep = []
                    for w, e, t0 in pos:
                        g = -(p[t + 1] - p[t]) / e - .08 / 252 * p[t] / e
                        if t + 1 - t0 >= H_:
                            g -= .001 * p[t + 1] / e
                        else:
                            keep.append((w, e, t0))
                        pl += w * g
                    pos = keep
                    out[t + 1] = pl / eq + rf.iloc[t]
                    eq *= 1 + out[t + 1]
                x = pd.Series(out, N.index)["2012":]
                m, b = spx.reindex(x.index), rf.reindex(x.index)
                bad = ~(np.isfinite(x) & np.isfinite(m) & np.isfinite(b))
                if bad.any():
                    print("left out, not a number:", [str(i.date()) for i in x.index[bad]][:4], int(bad.sum()), "x m b", x[bad].iloc[0], m[bad].iloc[0], b[bad].iloc[0])
                    x, m, b = x[~bad], m[~bad], b[~bad]
                k = x.std() / m.std()
                c = (1 + x).cumprod()
                y = (1 + x).groupby(x.index.year).prod() - 1
                al = np.linalg.lstsq(np.c_[np.ones(len(x)), m - b], x - b, rcond=None)[0]
                print(f"{f} {nm:28} hold {H_:3} {100 * (c.iloc[-1] ** (252 / len(x)) - 1):5.1f}% a year, Sharpe over bills {(x - b).mean() / x.std() * 252 ** .5:.2f} (S&P {(m - b).mean() / m.std() * 252 ** .5:.2f}), fall {100 * (c / c.cummax() - 1).min():.0f}, beta {al[1]:.2f}, beyond the S&P {100 * 252 * al[0]:.1f} a year | " + " ".join(f"{i % 100}:{100 * v:.0f}" for i, v in y.items()), flush=True)
