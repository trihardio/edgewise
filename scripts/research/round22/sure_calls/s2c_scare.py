"""The VIX-fund statement as a book, done properly. After a scare UVXY has nearly always been lower months later: short it then, small, in slices.
Each session with a signal 1/H of the allowance (half the account) is sold short at the NEXT session's real closing price (Yahoo's file of round 21, adjusted for splits), a fixed number of shares,
bought back H sessions later. 0.10% a side, borrow 8% a year on the current size, idle money in bills. 24 versions; the chain picks one each January by its past Sharpe over bills."""
from core import *

SIG = {"always": lambda q: q.VIX > 0, "VIX over 25": lambda q: q.VIX > 25, "VIX over 20, curve normal": lambda q: (q.VIX > 20) & (q.VIX < .95 * q.VIX3M), "curve normal": lambda q: q.VIX < .95 * q.VIX3M}


def book(p, s, H_, rf, cost=.001, fee=.08, gross=.5, lag=1):
    eq, out, pos, big = 1., np.zeros(len(p)), [], 0.
    for t in range(lag, len(p) - 1):
        pl = 0.
        if s[t - lag] and np.isfinite(p[t]):
            w = eq * gross / H_
            pos.append((w / p[t], t))
            pl -= abs(w) * cost
        sh = sum(a for a, _ in pos)
        pl -= sh * (p[t + 1] - p[t]) + sh * p[t] * fee / 252 if sh else 0.
        old = [a for a, t0 in pos if t + 1 - t0 >= H_]
        if old:
            pl -= abs(sum(old)) * p[t + 1] * cost
            pos = [x for x in pos if t + 1 - x[1] < H_]
        big = max(big, sh * p[t + 1] / max(eq, 1e-9))
        out[t + 1] = pl / eq + rf[t]
        eq *= 1 + out[t + 1]
        if eq <= 0:
            out[t + 1:] = 0
            break
    return out, big


if __name__ == "__main__":
    v = pd.read_parquet(RS / "round21/index_options/data/volpx.parquet").reset_index()
    v["Date"] = pd.to_datetime(v.Date)
    q = pd.read_parquet(RS / "round21/index_options/data/panel.parquet", columns=["spx", "VIX", "VIX3M", "rf"])
    q.index = pd.to_datetime(q.index)
    P = {f: v[v.t == f].set_index("Date")["Adj Close"].dropna() for f in ("UVXY", "VIXY")}
    ix = P["UVXY"].index.intersection(q.index)
    q = q.loc[ix]
    spx = q.spx if q.spx.abs().median() < .1 else q.spx.pct_change().fillna(0)      # the panel holds the daily return
    rf = q.rf.fillna(0).to_numpy()
    print("sessions", len(ix), ix[0].date(), ix[-1].date(), "| S&P a year %.1f%%, bills %.2f%%" % (100 * ((1 + spx).prod() ** (252 / len(ix)) - 1), 100 * 252 * rf.mean()))

    def st(x):
        x = x.dropna()
        m, b = spx.reindex(x.index), pd.Series(rf, ix).reindex(x.index)
        c = (1 + x).cumprod()
        A = np.c_[np.ones(len(x)), m - b]
        co = np.linalg.lstsq(A, x - b, rcond=None)[0]
        e = (x - b) - A @ co
        g = pd.Series(A[:, 0] * e, x.index)
        t = co[0] / (np.sqrt((g.groupby(x.index.to_period("M")).sum() ** 2).sum()) / len(x))
        mu = (1 + x).resample("ME").prod() - 1
        y = (1 + x).groupby(x.index.year).prod() - 1
        return f"{100 * (c.iloc[-1] ** (252 / len(x)) - 1):5.1f}% a year, Sharpe over bills {(x - b).mean() / x.std() * 252 ** .5:.2f} (S&P {(m - b).mean() / m.std() * 252 ** .5:.2f}), fall {100 * (c / c.cummax() - 1).min():.0f}, beta {co[1]:.2f}, beyond the S&P {100 * 252 * co[0]:.1f} (t {t:.1f}), months up {100 * (mu > 0).mean():.0f}% | " + " ".join(f"{i % 100}:{100 * k:.0f}" for i, k in y.items())

    R, R2 = {}, {}
    for f in ("UVXY", "VIXY"):
        p = P[f].reindex(ix).ffill().to_numpy()
        for nm, s in SIG.items():
            for H_ in (63, 126, 252):
                sg = s(q).fillna(False).to_numpy()
                x, big = book(p, sg, H_, rf)
                k = f"{f} {nm}, hold {H_}"
                R[k] = pd.Series(x, ix)["2012":]
                R2[k] = pd.Series(book(p, sg, H_, rf, .002, .16)[0], ix)["2012":]
                print(f"{k:44} largest size {100 * big:.0f}%", st(R[k]), flush=True)
    R, R2 = pd.DataFrame(R), pd.DataFrame(R2)
    b = pd.Series(rf, ix)
    for nm, X in (("1x", R), ("2x costs and fee", R2)):
        out, pk = [], {}
        for y in range(2015, 2027):
            h = R[: f"{y - 1}-12-31"].sub(b, axis=0).dropna(how="all")
            s = (h.mean() / h.std()).where(R[: f"{y - 1}-12-31"].min() > -.5)
            pk[y] = s.idxmax()
            out.append(X[pk[y]][str(y)])
        c = pd.concat(out)
        print("chain", nm, st(c))
        if nm == "1x":
            print(" picks", pk)
            c.rename("ret").rename_axis("date").to_csv(DATA / "returns_after_a_scare.csv")
    print("average of all versions that never lost half", st(R.loc[:, R.min() > -.5].mean(axis=1)["2015":]))
    g = [c for c in R if "VIX over" in c]
    print("average of the 12 after-a-scare versions", st(R[g].mean(axis=1)["2012":]), "\n  2x", st(R2[g].mean(axis=1)["2012":]))
    z = SIG["VIX over 25"](q).fillna(False)
    ev = (z & ~z.shift(1, fill_value=False).rolling(63).max().fillna(0).astype(bool))
    print("separate scares (VIX over 25, 63 sessions apart):", int(ev.sum()), [str(d.date()) for d in ix[ev]])
