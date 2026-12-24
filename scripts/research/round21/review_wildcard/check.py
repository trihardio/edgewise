"""Second pass: the lab's sizing in my own code, then the same rule with the petrol quotes the lab never downloaded."""
import glob, json, os, sys
import numpy as np, pandas as pd
from rebuild import *

def extra():
    g = lambda o, k: float(o.get(k + "_dollars") or o.get(k) or "nan"); R = []
    for f in glob.glob(H + "/data/cd/*.json"):
        t = os.path.basename(f)[:-5]
        try: C = json.load(open(f)).get("candlesticks") or []
        except ValueError: continue
        for c in C:
            b, a = c["yes_bid"], c["yes_ask"]; R.append((t, c["end_period_ts"], g(b, "close"), g(a, "close"), g(a, "high"), g(b, "low"), float(c.get("volume_fp") or c.get("volume") or 0)))
    return pd.DataFrame(R, columns="t ts bid ask ah bl vol".split())

def pro(a, days, cap=.01, late=False, feex=1., slip=0., which=S, start=5000., stake=.05):
    """lab's way: 5% a line, scaled down together to 20% a day; every setting runs a $start account and the ten are averaged, so cap .01 a setting = 1/10 of 10%"""
    a = a[a.P.notna() & a.s.isin(which)]; tot = np.zeros(len(days)); T = []
    for h in HRS:
        for ed in EDG:
            g = a[a.h == h]; y = g[g.P - g.ask - fee(g.ask) > ed]; n = g[g.bid - g.P - fee(g.bid) > ed]
            b = pd.concat([pd.DataFrame(dict(day=y.day, s=y.s, t=y.t, vol=y.nvol, p=(y.nask if late else y.ask) + slip, win=y.y, side="yes", nx=y.nask)),
                           pd.DataFrame(dict(day=n.day, s=n.s, t=n.t, vol=n.nvol, p=1 - (n.nbid if late else n.bid) + slip, win=1 - n.y, side="no", nx=1 - n.nbid))])
            b = b[(b.p > 0) & (b.p < 1)]; b["c"] = b.p + feex * fee(b.p); eq = start / 10; by = dict(list(b.groupby("day")))
            for i, d in enumerate(days):
                x = by.get(d)
                if x is None: continue
                w = min(stake, .20 / len(x)); k = np.floor(np.minimum(w * eq / x.c, cap * x.vol) * 10) / 10   # tenths of a contract: the lab floors at ten times the size
                pl = k * (x.win - x.c) - (k > 0) * .001 * feex; tot[i] += pl.sum(); eq += pl.sum(); T.append(x.assign(n=k, pl=pl, h=h, ed=ed)[k > 0])
    e = start + tot.cumsum(); return pd.Series(e / np.r_[start, e[:-1]] - 1, index=pd.DatetimeIndex(days)), pd.concat(T)

def show(r, tag):
    stat(r, tag); mo = (1 + r).groupby(r.index.month).prod() - 1; q = r["2026-10-01":]
    print(f"{'':34s} without best month {100*((1+mo.drop(mo.idxmax())).prod()-1):.1f}%, since October {100*((1+q).prod()-1):.1f}%, best 5 days share {r.nlargest(5).sum()/r.sum():.2f}")

if __name__ == "__main__":
    m, q = load(); x = extra(); print("fetched markets with candles", x.t.nunique(), "rows", len(x)); q2 = pd.concat([q, x]).drop_duplicates(["t", "ts"])
    z = m[(m.s == S[0]) & (m.v.astype(float) > 0)]; print("petrol markets that traded:", len(z), "lab has", z.t.isin(q.t).sum(), "now", z.t.isin(q2.t).sum())
    days = pd.date_range("2026-07-01", "2026-12-23").values; res = {}
    for nm, Q in (("lab quotes", q), ("all quotes", q2)):
        L = lines(m, Q); a, W = predict(L); n0, _ = predict(L, echo_on=False); print(f"\n=== {nm}: lines {len(L)}, first traded {a[a.P.notna()].day.min():%m-%d}"); print(W.groupby("h")[["a", "b", "c"]].last().round(2).T.to_string())
        a = a[a.day >= "2026-07-01"]; n0 = n0[n0.day >= "2026-07-01"]; r, T = pro(a, days); res[nm] = r; show(r, "lab sizing"); r.rename("ret").rename_axis("date").to_csv(H + f"/returns_{nm.replace(' ', '_')}.csv"); T.to_pickle(H + f"/data/T_{nm[:3]}.pkl")
        g = T.groupby("day").pl.sum(); print("bets", len(T), "markets", T.t.nunique(), "days", T.day.nunique(), "win", round(100 * T.win.mean(), 1), "avg R", round(((T.win - T.c) / T.c).mean(), 3), "money R", round(T.pl.sum() / (T.n * T.c).sum(), 3), "cost moved in an hour c", round(100 * (T.nx - T.p).mean(), 2), "by hour", T.groupby("h").pl.sum().round().to_dict(), "side", T.groupby("side").pl.sum().round().to_dict(), "product", T.groupby("s").pl.sum().round().to_dict())
        nw = T[~T.t.isin(set(q.t))]; big = pro(a[~a.t.isin(set(q.t))], days)[0] if len(nw) else None
        if len(nw): print("only markets the lab never had: bets", len(nw), "markets", nw.t.nunique(), "days", nw.day.nunique(), "win", round(100 * nw.win.mean(), 1), "c a bet", round(100 * (nw.win - nw.c).mean(), 2), "profit", round(nw.pl.sum())); show(big, "book of only those markets")
        for tag, kw in (("petrol", dict(which=S[:1])), ("diesel", dict(which=S[1:])), ("an hour later", dict(late=True)), ("2x fee, 1c worse", dict(feex=2, slip=.01)), ("10% of an hour over all settings", dict(cap=.05)), ("petrol, that size", dict(cap=.05, which=S[:1])), ("$20,000", dict(start=20000.)), ("$50,000", dict(start=50000.))): show(pro(a, days, **kw)[0], tag)
        show(pro(n0, days)[0], "no echo term"); show(pro(n0, days, which=S[:1])[0], "no echo term, petrol")
    lab = pd.read_csv(H + "/../wildcard/returns_pump_echo_average.csv", index_col=0, parse_dates=True).ret; stat(lab, "lab file"); print("daily correlation with lab file", {k: round(v.corr(lab), 3) for k, v in res.items()}, "biggest daily gap", {k: round((v - lab).abs().max(), 4) for k, v in res.items()})
