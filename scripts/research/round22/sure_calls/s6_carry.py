"""Statement 6: 'the next 30 days of carry are positive after costs', and 'beat Treasury bills'. Own the coin on a spot market, short the same number of coins on a perpetual.
Fills at the 00:00 UTC open after the decision, both legs out H days later at the open, real funding, all four fees and slippage, on all the money tied up (coin plus a third as margin).
A coin whose bars stop is closed at its last price on each leg. Then dated futures: the premium is locked on the first day, the coin itself is the margin."""
from core import *

sys.path.insert(0, str(RS / "round20/carry"))
import eng as E

IDX = E.IDX
tb = pd.Series(E.tbill(), IDX)
SP = ("spot", "bs", "gs")
PV = ("bn", "by", "hl")


def ff(x):
    """last price kept only after the series has ended for good"""
    return x.ffill()


def pairs(H):
    out = []
    for sv in SP:
        so, sq, sc = E.P(sv, "o"), E.P(sv, "q"), E.P(sv, "c")
        for pv in PV:
            po, pq, pc, pf = E.P(pv, "o"), E.P(pv, "q"), E.P(pv, "c"), E.P(pv, "f")
            cols = sorted(set(so) & set(po) & set(pf))
            a, b, fu = so[cols], po[cols], pf[cols].fillna(0)
            q1, q2 = (x[cols].rolling(30, min_periods=20).median().shift(1) for x in (sq, pq))
            ok = (q1 >= 5e5) & (q2 >= 5e6) & a.notna() & b.notna() & ((b / a - 1).abs() < .03)
            fc = sc[cols].where(sc[cols] > 0)
            pcl = pc[cols].where(pc[cols] > 0)
            a2, b2 = a.fillna(ff(fc).shift(1)), b.fillna(ff(pcl).shift(1))
            cum = (fu * (pcl.ffill() / 1)).cumsum()                                   # funding in dollars per coin
            m = {n: fu.rolling(n, min_periods=max(1, int(.8 * n))).mean().shift(1) for n in (1, 3, 7, 14, 30, 60)}
            pos = (fu > 0).rolling(30, min_periods=20).mean().shift(1)
            sd = fu.rolling(30, min_periods=20).std().shift(1)
            lr = np.log(pcl / pcl.shift(1))
            v30, r30, r7 = lr.rolling(30, min_periods=20).std().shift(1), np.log(pcl / pcl.shift(30)).shift(1), np.log(pcl / pcl.shift(7)).shift(1)
            mk = m[7].median(axis=1)
            btc = m[7]["BTC"] if "BTC" in cols else m[7].median(axis=1)
            low30 = fu.rolling(30, min_periods=20).min().shift(1)
            n = len(IDX)
            ti, ci = np.nonzero(ok.to_numpy())
            keep = (ti + H < n) & (ti % 2 == 0)
            ti, ci = ti[keep], ci[keep]
            A, Bp, A2, B2, Cm = a.to_numpy(), b.to_numpy(), a2.to_numpy(), b2.to_numpy(), cum.to_numpy()
            e1, e2 = A[ti, ci], Bp[ti, ci]
            fund = (Cm[ti + H - 1, ci] - np.where(ti > 0, Cm[ti - 1, ci], 0)) / e2
            slp = np.array([E.THIN.get(sv, 0) if sv in E.THIN else E.slip(c) for c in cols])[ci] + np.array([E.slip(c) for c in cols])[ci]
            cost = 2 * (E.FEE[sv] + E.FEE[pv]) + 2 * slp
            pnl = (A2[ti + H, ci] / e1 - 1) - (B2[ti + H, ci] / e2 - 1) + fund - cost
            d = pd.DataFrame(dict(t=IDX[ti], coin=np.array(cols)[ci], sv=sv, pv=pv, net=pnl / (4 / 3), fund=fund, cost=cost, basis=e2 / e1 - 1))
            for k, x in dict(m1=m[1], m3=m[3], m7=m[7], m14=m[14], m30=m[30], m60=m[60], pos=pos, sd=sd, v30=v30, r30=r30, r7=r7, low30=low30, lq=np.log10(q1), lp=np.log10(q2)).items():
                d[k] = x.to_numpy()[ti, ci]
            d["mk"], d["btc"] = mk.to_numpy()[ti], btc.to_numpy()[ti]
            out.append(d)
    d = pd.concat(out, ignore_index=True)
    d["bill"] = tb.rolling(H).sum().shift(-H).reindex(d.t).to_numpy()
    d["tot"] = d.net
    return d


if __name__ == "__main__":
    R = []
    for H in (30, 7):
        d = pairs(H).dropna(subset=["net", "m7"])
        d["t"] = d.t.dt.tz_localize(None)
        d["bill"] = d.bill.fillna(d.bill.median())
        d["end"] = d.t + pd.Timedelta(days=H + 1)
        d["block"] = (d.t - pd.Timestamp("2020-01-01")).dt.days // H
        # one pair a coin a day: the one whose weekly funding less costs is best
        d["pre"] = np.minimum(d.m7, d.m3) * H - d.cost
        d = d.sort_values("pre", ascending=False).drop_duplicates(["t", "coin"]).sort_values(["t", "coin"]).reset_index(drop=True)
        F = ["m1", "m3", "m7", "m14", "m30", "m60", "pos", "sd", "v30", "r30", "r7", "low30", "lq", "lp", "mk", "btc", "basis", "pre", "cost"]
        X = d[F].to_numpy("f4")
        print(H, "rows", len(d), "coins", d.coin.nunique(), d.t.min().date(), d.t.max().date(), "coins a day by year", d.groupby(d.t.dt.year).apply(lambda g: round(g.groupby("t").size().mean(), 1)).to_dict(), flush=True)
        for nm, y in ((f"carry positive, {H} days", d.net > 0), (f"carry beats bills, {H} days", d.net > d.bill)):
            p, imp = walk(X, y.to_numpy(int), d.t, d.end, 2021, seeds=1, min_leaf=200)
            z = d[["t", "end", "coin", "sv", "pv", "net", "bill", "block", "pre", "m7"]].assign(p=p, hit=y.astype(float)).dropna(subset=["p"])
            z.to_parquet(DATA / f"s6_{'pos' if 'pos' in nm else 'bill'}_{H}.parquet")
            R += curve(z, 2022, name=nm)[0]
            print(nm, pd.Series(imp, F).sort_values(ascending=False).index[:7].tolist())
        for nm, k in (("BTC, ETH", d.coin.isin(["BTC", "ETH"])), ("majors, week's funding pays the costs in H", d.coin.isin(list(E.MAJ)) & (d.pre > 0)), ("any coin, pre>0", d.pre > 0), ("any coin, pre>1%", d.pre > .01), ("any coin, pre>3%", d.pre > .03)):
            g = d[k & (d.t.dt.year >= 2022)].assign(hit=lambda x: (x.net > 0).astype(float))
            R.append(dict(call=f"carry positive {H}: {nm}", want="rule", rule="fixed", **show(g, months=59)))
    table(R)
    pd.DataFrame(R).to_csv(DATA / "s6.csv", index=False)
    # dated futures, held to delivery: what was locked in on the day, and what came out
    X_ = pd.DatetimeIndex([x.normalize() - pd.Timedelta(days=(x.weekday() - 4) % 7) for x in pd.date_range("2020-09-01", "2027-12-31", freq="QE", tz="UTC")])
    rows = []
    for c in ("BTC", "ETH", "BNB", "SOL", "XRP"):
        for q in ("cq", "nq"):
            f = E.D / f"fut_cm_{c}_{q}.parquet"
            x = pd.read_parquet(f).reindex(IDX)
            col = "o" if "o" in x else x.columns[0]
            s, sc = E.P("spot", "o")[c], E.P("spot", "c")[c]
            for t in IDX[::7]:
                e = X_[X_ > t]
                if not len(e) or len(e) < 2:
                    continue
                e = e[0] if q == "cq" else e[1]
                days = (e - t).days
                if days < 14 or e > IDX[-2]:
                    continue
                fo, so = x[col].get(t), s.get(t)
                fin = s.get(e)
                if not (fo and so and fin) or not np.isfinite([fo, so, fin]).all():
                    continue
                fee = .001 + .0002 + .0005 + .0003 + (0 if c == "BTC" else .0006) + .00015 + .001 + .0002
                prem = fo / so - 1
                # coin-margined: one coin, short one coin's worth of dollars at fo: ends at (dollars locked) = so-units; coin sold at delivery price
                net = prem - fee
                rows.append(dict(coin=c, q=q, t=t.tz_localize(None), days=days, prem=prem, net=net, ann=(1 + net) ** (365 / days) - 1, bill=tb.loc[t:e].sum()))
    z = pd.DataFrame(rows)
    z.to_parquet(DATA / "s6_dated.parquet")
    z["y"] = z.t.dt.year
    print("\ndated futures, premium locked less all fees against bills over the same days")
    print(z.groupby(["y"]).apply(lambda g: pd.Series(dict(n=len(g), prem=100 * g.prem.mean(), days=g.days.mean(), net_ann=100 * g.ann.median(), beats_bill=100 * (g.net > g.bill).mean(), positive=100 * (g.net > 0).mean()))).round(1).to_string())
