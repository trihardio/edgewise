"""Statement 2: 'this fund will be lower h sessions from now', for funds built to lose: VIX futures funds and daily-reset leveraged and inverse funds.
Prices: ProShares' own file of net asset values, every fund it lists today (round 21, etf_flows). Hole: funds it closed are missing.
Trade behind it: short a fixed number of shares at the next day's value, never resized. Costs 0.10% round trip and a borrow fee of 5% a year (VIX funds 8%). Interest on the
short's cash is taken as equal to the dividends these funds pay out."""
from core import *

FAM = {"VIXlong": ["VIXY", "UVXY", "VIXM"], "VIXshort": ["SVXY"]}


def funds():
    d = pd.read_parquet(RS / "round21/etf_flows/data/nav.parquet", columns=["s", "d", "nav"])
    d = d[(d.d.dt.dayofweek < 5) & (d.nav > 0)]
    return d.pivot(index="d", columns="s", values="nav").sort_index()


if __name__ == "__main__":
    N = funds()
    px = pd.read_parquet(ROOT / "data/cache/brief/predict_daily.parquet", columns=["^GSPC"])
    px.index = pd.to_datetime(px.index)
    sp = px["^GSPC"].reindex(N.index).ffill()
    q = pd.read_parquet(RS / "round21/index_options/data/panel.parquet", columns=["VIX", "VIX3M", "rf"])
    q.index = pd.to_datetime(q.index)
    q = q.reindex(N.index).ffill(limit=5)
    r = N.pct_change(fill_method=None)
    jump = (r.abs() > .6).sum()
    print(N.shape, N.index[0].date(), N.index[-1].date(), "| days with a move over 60% (splits not adjusted?):", jump[jump > 0].to_dict())
    lr = np.log1p(r.clip(-.95, 3))
    msp = np.log(sp / sp.shift(1))
    beta_ = lr.rolling(250, min_periods=120).cov(msp).div(msp.rolling(250, min_periods=120).var(), axis=0)
    v60 = lr.rolling(60, min_periods=40).std() * 252 ** .5
    # drag a daily-reset fund pays: with leverage L on a base of variance s2 it loses (L^2 - L) / 2 * s2 a year against L times the base
    f = {"v20": lr.rolling(20, min_periods=15).std() * 252 ** .5, "v60": v60, "v250": lr.rolling(250, min_periods=120).std() * 252 ** .5, "beta": beta_, "r20": lr.rolling(20).sum(), "r60": lr.rolling(60).sum(), "r250": lr.rolling(250, min_periods=120).sum(),
         "slope_all": np.log(N).sub(np.log(N.bfill().iloc[0])).div(N.notna().cumsum())}
    g = {"sp60": msp.rolling(60).sum(), "sp200": sp / sp.rolling(200).mean() - 1, "vix": q.VIX, "term": q.VIX / q.VIX3M, "rf": q.rf}
    R = []
    vixl = [c for c in FAM["VIXlong"] if c in N]
    for h in (21, 63, 126, 252):
        G = N.shift(-1 - h) / N.shift(-1)
        m = (G.notna() & v60.notna()).to_numpy().copy()
        m[np.arange(len(N)) % 5 != 0] = False
        ti, ci = np.nonzero(m)
        X = np.column_stack([v.to_numpy()[ti, ci] for v in f.values()] + [v.to_numpy()[ti] for v in g.values()] + [N.columns.isin(vixl)[ci]]).astype("f4")
        gg = G.to_numpy()[ti, ci]
        t = N.index[ti]
        end = pd.DatetimeIndex(np.r_[N.index, pd.bdate_range(N.index[-1] + pd.Timedelta(days=1), periods=300)][ti + h + 2])
        vx = N.columns.isin(vixl)[ci]
        net = 1 - gg - .001 - np.where(vx, .08, .05) * h / 252 * (1 + gg) / 2
        y = (gg < 1).astype(int)
        p, imp = walk(X, y, t, end, 2011, seeds=2, min_leaf=200)
        d = pd.DataFrame(dict(t=t, end=end, p=p, hit=y.astype(float), net=net, s=N.columns[ci], block=ti // h, vx=vx, up=gg - 1)).dropna(subset=["p"])
        d.to_parquet(DATA / f"s2_{h}.parquet")
        months = 180
        R += curve(d, 2013, name=f"any geared fund lower in {h} sessions", months=months)[0]
        a = d[d.vx & (d.t.dt.year >= 2013)]
        R.append(dict(call=f"VIX fund lower in {h}, always", want="all", rule="-", **show(a, months=months)))
        for s_ in vixl:
            R.append(dict(call=f"{s_} lower in {h}, always", want="all", rule="-", **show(a[a.s == s_], months=months)))
        c = a.merge(pd.DataFrame(dict(term=g["term"], vix=q.VIX)), left_on="t", right_index=True)
        for nm, k in (("term<0.92", c.term < .92), ("term<0.92, VIX>16", (c.term < .92) & (c.vix > 16)), ("VIX>25", c.vix > 25), ("VIX>30", c.vix > 30)):
            R.append(dict(call=f"VIX fund lower in {h}, {nm}", want="rule", rule="fixed", **show(c[k], months=months)))
        print(h, "years of data", d.t.dt.year.min(), d.t.dt.year.max(), flush=True)
    table(R)
    pd.DataFrame(R).to_csv(DATA / "s2.csv", index=False)
