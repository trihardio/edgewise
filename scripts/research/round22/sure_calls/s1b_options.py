"""What a 'will not close below this floor' call earns when it is sold: puts under the floor (and calls over the ceiling) on Bitcoin and Ether, seven days, real traded prices.
Each Friday the floor for the next Friday 08:00 UTC is made from returns known at 12:00 UTC (split conformal, all history since 2018). Sold: the listed strike at or under the floor,
at the median traded price of 12:00 to 19:59 UTC the same day, less half a spread (4 bp of the index, more in early years, as measured by the reviewer of round 19) and Deribit's
fee (3 bp of the index, at most 12.5% of the option). Result in dollars as a share of the coin's price, fully cash-backed, held to expiry."""
from core import *

RO = RS / "round19"
ERA = {2019: 2., 2020: 1.6, 2021: 1.4, 2022: 1.25, 2023: 1.1}


def floors(c, tail):
    s = pd.read_parquet(RO / f"options/data/perp_{c}.parquet").perp
    x = s[s.index.hour == 12]
    r = np.log(x / x.shift(1))
    e = [r.pow(2).ewm(halflife=k, min_periods=40).mean() for k in (10, 30, 120)]
    sd = np.sqrt(sum(e) / 3) * np.sqrt(164 / 24)
    end = s.reindex(x.index + pd.Timedelta(hours=164)).to_numpy()
    z = pd.Series(np.log(end / x.to_numpy()), x.index) / sd
    out = {}
    for lev in LEVELS:
        q = []
        for t in x.index:
            past = z[: t - pd.Timedelta(hours=165)].dropna()
            q.append(np.quantile(past, 1 - lev if tail < 0 else lev) if len(past) > 150 and t.dayofweek == 4 else np.nan)
        out[lev] = x * np.exp(pd.Series(q, x.index) * sd)
    return x, pd.DataFrame(out)


if __name__ == "__main__":
    T = []
    for c in ("BTC", "ETH"):
        w = pd.read_parquet(RO / f"review_options/data/win_{c}.parquet", columns=["close", "volume", "t", "K", "cp", "S1", "exp", "ty", "fri", "h"])
        w = w[(w.h >= 12) & (w.ty.between(6.2 / 365, 7.4 / 365))]
        pr = w.groupby(["fri", "cp", "K"]).agg(px=("close", "median"), S=("S1", "first"), exp=("exp", "first"), n=("close", "size")).reset_index()
        dl = pd.read_parquet(RO / f"options/data/delivery_{c}.parquet").delivery
        for tail in (-1, 1):
            x, F = floors(c, tail)
            for lev in LEVELS:
                for f, g in pr[pr.cp == tail].groupby("fri"):
                    t = pd.Timestamp(f) + pd.Timedelta(hours=12)
                    b = F[lev].get(t)
                    if b is None or not np.isfinite(b):
                        continue
                    k = g[g.K <= b].nlargest(1, "K") if tail < 0 else g[g.K >= b].nsmallest(1, "K")
                    fin = dl.get(g.exp.iloc[0])
                    if fin is None:
                        continue
                    S = x[t]
                    row = dict(coin=c, side="put" if tail < 0 else "call", lev=lev, t=t.tz_localize(None), S=S, bound=b, held=(fin >= b) if tail < 0 else (fin <= b), fin=fin)
                    if len(k):
                        k = k.iloc[0]
                        cost = 4e-4 * ERA.get(t.year, 1.)
                        got = max(k.px - cost, 0) - min(3e-4, .125 * k.px)
                        pay = max(k.K - fin, 0) / S if tail < 0 else max(fin - k.K, 0) / S
                        row |= dict(K=k.K, px=k.px, net=got - pay, net2=max(k.px - 2 * cost, 0) - 2 * min(3e-4, .125 * k.px) - pay, sold=got > 0)
                    T.append(row)
    d = pd.DataFrame(T)
    d.to_parquet(DATA / "s1b.parquet")
    print("weeks", d.t.dt.date.nunique(), d.t.min().date(), d.t.max().date())
    rows = []
    for (c, s, lev), g in d[d.t.dt.year >= 2020].groupby(["coin", "side", "lev"]):
        q = g[g.sold == True].copy()  # noqa: E712
        yr = q.groupby(q.t.dt.year).net.sum() * 100
        won = q.net > 0
        rows.append(dict(coin=c, side=s, stated=int(100 * lev), weeks=len(g), held=100 * g.held.mean(), sold=len(q), win=100 * won.mean(), prem_bp=1e4 * q.px.median(), avg_bp=1e4 * q.net.mean(), avg2x_bp=1e4 * q.net2.mean(), wrong_bp=1e4 * q.net[~won].mean(), worst_pct=100 * q.net.min(), a_year=100 * q.net.sum() / (len(g) / 52), years=" ".join(f"{v:.1f}" for v in yr)))
    print(pd.DataFrame(rows).to_string(index=False, float_format=lambda v: f"{v:.1f}"))
    pd.DataFrame(rows).to_csv(DATA / "s1b.csv", index=False)
