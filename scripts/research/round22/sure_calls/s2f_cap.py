"""After a Scare with a hard cap: whenever the short is worth more than `cap` of the account it is bought back down to it the same evening (paid for). Prices: rebuilt 1.5x VIX futures fund to 3 October 2011,
real UVXY after it (which was 2x until 27 February 2018). Signal, hold and cap chosen each January from 2006 on by past Sharpe over bills, traded from 2009."""
from s2c_scare import *

SIG2 = {"VIX over 20": lambda q: q.VIX > 20, "VIX over 25": lambda q: q.VIX > 25, "VIX over 20, curve normal": SIG["VIX over 20, curve normal"], "VIX over 25, curve normal": lambda q: (q.VIX > 25) & (q.VIX < .95 * q.VIX3M),
        "VIX 20% under its 20-day high, over 18": lambda q: (q.VIX < .8 * q.VIX.rolling(20).max()) & (q.VIX > 18)}


def capped(p, s, H_, rf, cap, cost=.001, fee=.08, gross=.5):
    eq, out, sh, due = 1., np.zeros(len(p)), 0., np.zeros(len(p) + 1)      # due: shares to buy back, by day; a cut shrinks all slices alike
    for t in range(1, len(p) - 1):
        pl = 0.
        if s[t - 1]:
            a = eq * gross / H_ / p[t]
            sh += a
            due[min(t + H_, len(p))] += a
            pl -= a * p[t] * cost
        pl -= sh * (p[t + 1] - p[t]) + sh * p[t] * fee / 252
        d = due[t + 1]
        if d:
            sh -= d
            pl -= d * p[t + 1] * cost
        e = eq * (1 + pl / eq + rf[t])
        if e <= 0:
            out[t + 1] = -1
            break
        if sh * p[t + 1] > cap * e:
            k = cap * e / (sh * p[t + 1])
            e -= sh * (1 - k) * p[t + 1] * cost
            sh *= k
            due[t + 2:] *= k
        out[t + 1] = e / eq - 1
        eq = e
    return out


if __name__ == "__main__":
    q = pd.read_parquet(RS / "round21/index_options/data/panel.parquet", columns=["spx", "VIX", "VIX3M", "rf", "vx"])
    q.index = pd.to_datetime(q.index)
    q = q[q.vx.notna()]
    v = pd.read_parquet(RS / "round21/index_options/data/volpx.parquet").reset_index()
    v["Date"] = pd.to_datetime(v.Date)
    u = v[v.t == "UVXY"].set_index("Date")["Adj Close"].dropna().pct_change()
    r = (np.maximum(1.5 * q.vx, -.95) - .0095 / 252).where(q.index <= "2011-10-04", u.reindex(q.index)).fillna(0)
    p, rf, ix = np.cumprod(1 + r.to_numpy()), q.rf.fillna(0).to_numpy(), q.index
    b = pd.Series(rf, ix)

    def st(x, a, z="2026-12-21"):
        x, m, bb = x[a:z], q.spx[a:z], b[a:z]
        c = (1 + x).cumprod()
        A = np.c_[np.ones(len(x)), m - bb]
        co = np.linalg.lstsq(A, x - bb, rcond=None)[0]
        e = (x - bb) - A @ co
        t = co[0] / (np.sqrt((e.groupby(x.index.to_period("M")).sum() ** 2).sum()) / len(x))
        y = (1 + x).groupby(x.index.year).prod() - 1
        return f"{100 * (c.iloc[-1] ** (252 / len(x)) - 1):5.1f}% a year, Sharpe over bills {(x - bb).mean() / x.std() * 252 ** .5:.2f} (S&P {(m - bb).mean() / m.std() * 252 ** .5:.2f}), fall {100 * (c / c.cummax() - 1).min():.1f}, beyond the S&P {100 * 252 * co[0]:.1f} (t {t:.1f}) | " + " ".join(f"{i % 100}:{100 * k:.0f}" for i, k in y.items())

    R, R2 = {}, {}
    for nm, f in SIG2.items():
        s = f(q).fillna(False).to_numpy()
        for h in (63, 126, 252):
            for cap in (.05, .1, .15, .2, .3):
                R[nm, h, cap] = pd.Series(capped(p, s, h, rf, cap), ix)
                R2[nm, h, cap] = pd.Series(capped(p, s, h, rf, cap, .002, .16), ix)
    R, R2 = pd.DataFrame(R), pd.DataFrame(R2)
    for cap in (.05, .1, .15, .2, .3):
        print(f"cap {cap:.0%}, average of {len(SIG2) * 3} versions, 2006-07 on:", st(R.xs(cap, axis=1, level=2).mean(axis=1), "2006-07"))
    for nm, X in (("1x", R), ("2x costs and fee", R2)):
        out, pk = [], {}
        for y in range(2009, 2027):
            h = R["2006-07":f"{y - 1}-12-31"].sub(b["2006-07":f"{y - 1}-12-31"], axis=0)
            pk[y] = (h.mean() / h.std()).idxmax()
            out.append(X[pk[y]][str(y)])
        c = pd.concat(out)
        print("\nchain", nm, "2009 on:", st(c, "2009"), "\n   2012 on:", st(c, "2012"))
        if nm == "1x":
            h = R["2006-07":].sub(b["2006-07":], axis=0)
            k = (h.mean() / h.std()).idxmax()
            print("   pick for 2027:", k)
            pd.DataFrame([dict(signal=j[0], hold=j[1], cap=j[2], a_year=100 * ((1 + R[j]["2009":]).prod() ** (252 / len(R["2009":])) - 1), sharpe=(R[j]["2009":] - b["2009":]).mean() / R[j]["2009":].std() * 252 ** .5, fall=100 * ((1 + R[j]["2006-07":]).cumprod() / (1 + R[j]["2006-07":]).cumprod().cummax() - 1).min()) for j in R]).to_csv(DATA / "s2f.csv", index=False)
            print("   picks", {y: f"{k[0]}, {k[1]}, {k[2]:.0%}" for y, k in pk.items()})
            c.rename("ret").rename_axis("date").to_csv(H / "returns_after_a_scare.csv")
    k = ("VIX over 20, curve normal", 126, .15)
    print("\none plain version, in 2008:", st(R[k], "2006-07"), "\n  worst day %.1f%%, worst month %.1f%%" % (100 * R[k].min(), 100 * ((1 + R[k]).resample("ME").prod() - 1).min()))
    print("versions", R.shape[1])
