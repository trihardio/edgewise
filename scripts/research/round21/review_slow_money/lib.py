"""Reviewer's own series and engine for slow_money, written from the lab's words before opening its code."""
from pathlib import Path
import itertools, numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; RS = ME.parents[1]; LAB = ME.parent / "slow_money"
END = pd.Timestamp("2026-12-21")
VOLS = [.08, .10, .12, .14, .16, .18, .20]; FL = [0., .5, 1.]; COMBOS = list(itertools.product(FL, VOLS)); SLICES = [0, 3, 6, 9, 12, 15]

def usd(goldlag=False):
    """Daily total returns: SPX NDX GLD ITB cash. goldlag=True holds each 1999-2000 monthly gold price until the month is over (no drawing between months)."""
    a = pd.read_parquet(RS / "round19/us_leverage/data/yahoo.parquet")["Adj Close"]
    F = pd.read_parquet(RS / "round19/us_leverage/data/fred.parquet", columns=["DGS10", "DTB3", "NASDAQCOM"])
    days = a["^GSPC"].dropna().index; days = days[(days >= "1968-06-18") & (days <= END)]
    def px(t): return a[t].reindex(days).dropna().pct_change().dropna()
    def join(*s):
        o = s[0]
        for x in s[1:]: o = pd.concat([x[x.index < o.index[0]], o])
        return o.reindex(days).fillna(0.)
    raw = (RS / "round19/us_leverage/data/F-F_Research_Data_Factors_daily.csv").read_text(errors="replace").splitlines()
    ff = {l[:8]: [float(v) for v in l.split(",")[1:5]] for l in raw if l[:8].isdigit()}
    ff = pd.DataFrame(ff).T; ff.index = pd.to_datetime(ff.index); mkt = (ff[0] + ff[3]) / 100
    y = F.DGS10.ffill() / 100; c = y.shift(1); d = (1 + y / 2) ** -20; bond = (c / y * (1 - d) + d - 1 + c / 252).reindex(days).dropna()
    X = pd.DataFrame(index=days)
    X["SPX"] = join(px("SPY"), px("^SP500TR"), px("VFINX"), mkt.reindex(days).dropna())
    X["NDX"] = join(px("QQQ"), px("^NDX"), F.NASDAQCOM.reindex(days).dropna().pct_change().dropna()); X.loc[:"1971-02-08", "NDX"] = np.nan
    X["ITB"] = join(px("IEF"), px("VFITX"), bond)
    g = pd.read_csv(LAB / "data/audem.csv", skiprows=10, header=None, usecols=[0, 1], names=["d", "v"], encoding="utf-8-sig")
    g = pd.Series(pd.to_numeric(g.v, errors="coerce").to_numpy(), pd.to_datetime(g.d)).dropna()
    fx = pd.read_parquet(RS / "round20/macro_new/data/bis_xru.parquet", columns=["DE"]).DE.dropna(); fx.index = pd.to_datetime(fx.index)
    k = 1.95583 if fx.loc["1998-06"].mean() < 1.2 else 1.  # BIS quotes the old mark in euro
    gd = (g / (fx.reindex(g.index).ffill() * k)).dropna().loc[:"1998-12-31"] * 31.1034768 / 1000
    gm = pd.read_csv(LAB / "data/goldm.csv"); gm = pd.Series(gm.Price.astype(float).to_numpy(), pd.to_datetime(gm.Date + "-01")).loc["1998-12":"2000-09"]
    gc = a["GC=F"].reindex(days).dropna(); gl = a["GLD"].reindex(days).dropna()
    if goldlag: gm.index = gm.index + pd.offsets.MonthEnd(0); mid = gm.reindex(days.union(gm.index)).ffill().reindex(days)
    else: gm.index = gm.index + pd.Timedelta(days=14); mid = gm.reindex(days.union(gm.index)).interpolate("time").reindex(days)
    a1 = gd.reindex(days, method="ffill", limit=5).pct_change(fill_method=None); a2 = mid.pct_change(fill_method=None)
    G = a1.loc[:"1998-12-31"]; G = pd.concat([G, a2.loc["1999-01-01":gc.index[0]], gc.pct_change().dropna().loc[:gl.index[0]], gl.pct_change().dropna()])
    G = G[~G.index.duplicated(keep="last")]; X["GLD"] = G.reindex(days).fillna(0.)
    X["cash"] = (F.DTB3.ffill() / 100 / 252).reindex(days, method="ffill").shift(1).bfill()
    return X

def value(days):
    """Monthly expanding-rank value scores in [-1, 1], one row per session (known at that close)."""
    s = pd.read_csv(LAB / "data/shiller.csv", index_col=0, parse_dates=True)
    F = pd.read_parquet(RS / "round19/us_leverage/data/fred.parquet", columns=["DGS10", "DTB3"]).ffill()
    me = pd.Series(days, days).groupby([days.year, days.month]).last(); me = pd.DatetimeIndex(me)
    per = me.to_period("M")
    cpi = s["Consumer Price Index"].where(s["Consumer Price Index"] > 0); inf = cpi.pct_change(12) * 100; inf.index = inf.index.to_period("M")
    i = inf.dropna().reindex(per - 2).ffill().to_numpy()
    e = (100 / s.PE10.where(s.PE10 > 0)); e.index = e.index.to_period("M"); e = e.dropna().reindex(per - 1).ffill().to_numpy()
    y10 = F.DGS10.reindex(me, method="ffill").to_numpy(); y3 = F.DTB3.reindex(me, method="ffill").to_numpy()
    er = lambda v: (pd.Series(v, me).expanding(24).rank(pct=True) * 2 - 1)
    V = pd.DataFrame({"SPX": er(e - (y10 - i)), "ITB": (er(y10 - i) + er(y10 - y3)) / 2, "GLD": er(-(y3 - i))}); V["NDX"] = V.SPX
    return V.reindex(days).ffill().fillna(0.), pd.Series(e, me)

def decisions(days, k):
    """(decision row, quarter flag): k sessions after the last session of each month."""
    m = days.to_period("M"); last = np.flatnonzero(np.r_[m[1:] != m[:-1], False])  # an unfinished last month is not a month end
    return [(p + k, days[p].month % 3 == 0) for p in last if p + k + 1 < len(days)]

def dial_all(X, assets, lb=(63, 126, 189, 252)):
    L = np.log1p(X[assets].fillna(0)).cumsum(); C = np.log1p(X.cash).cumsum(); D = 0
    for n in lb: D = D + (L.diff(n).sub(C.diff(n), axis=0) > 0).astype(float)
    ok = X[assets].notna().rolling(max(lb)).min().fillna(0) == 1
    return (D / len(lb)).where(ok)

def weights(X, V, sets, dial, hl=126, start=260):
    """dict slice -> (rows, W[n, combos, mixes, assets], quarterly mask). Mix order: set x base x tilt x freq."""
    A = [c for c in X.columns if c != "cash"]; R = X[A].fillna(0).to_numpy(); n = len(X); lam = .5 ** (1 / hl)
    S = np.zeros((len(A), len(A))); need = {}; T = {}
    for k in SLICES:
        for p, q in decisions(X.index, k):
            if p >= start: need.setdefault(p, []).append((k, q))
    mixes = list(itertools.product(sets, ("eq", "iv"), (0, 1), ("m", "q")))
    D = dial.to_numpy(); Vv = V[A].to_numpy(); out = {k: ([], [], []) for k in SLICES}
    ia = [np.array([A.index(a) for a in s]) for s in sets]; w0 = 1.; tot = 0.
    for t in range(n):
        S = lam * S + (1 - lam) * np.outer(R[t], R[t]); tot = lam * tot + (1 - lam)
        if t not in need: continue
        cov = S / tot * 252; W = np.zeros((len(COMBOS), len(mixes), len(A)))
        for j, (s, b, tl, f) in enumerate(mixes):
            ii = [A.index(a) for a in s if not np.isnan(D[t, A.index(a)])]
            if not ii: continue
            ii = np.array(ii); w = np.ones(len(ii)) if b == "eq" else 1 / np.sqrt(np.diag(cov)[ii] + 1e-12); w = w / w.sum()
            if tl: w = w * (1 + .5 * Vv[t, ii])
            for c, (fl, tv) in enumerate(COMBOS):
                x = w * (fl + (1 - fl) * D[t, ii]); sd = np.sqrt(x @ cov[np.ix_(ii, ii)] @ x)
                if sd > 0: W[c, j, ii] = x * min(tv / sd, 1 / x.sum())
        for k, q in need[t]: out[k][0].append(t); out[k][1].append(W); out[k][2].append(q)
    qm = np.array([m[3] == "q" for m in mixes])
    return {k: (np.array(v[0]), np.array(v[1]), np.array(v[2]), qm) for k, v in out.items()}, A, mixes

def simulate(X, A, rows, W, isq, qm, cost, delay=1):
    """Daily returns [days, combos, mixes]. Trade at the close `delay` sessions after the decision; weights drift between trades."""
    R = X[A].fillna(0).to_numpy(); c = X.cash.to_numpy(); n = len(X); nc, nm = W.shape[1:3]; out = np.zeros((n, nc, nm), "float32")
    h = np.zeros((nc, nm, len(A))); cb = np.ones((nc, nm)); cost = np.broadcast_to(cost, (len(A),)); first = np.zeros(nm, bool); turn = np.zeros((nc, nm))
    ev = {int(r) + delay: i for i, r in enumerate(rows)}; c = np.where(np.isnan(c), 0, c)
    for t in range(n):
        g = h * (1 + R[t]); cc = cb * (1 + c[t]); v = g.sum(-1) + cc; r = v - 1; h = g / v[..., None]; cb = cc / v
        if t in ev:
            i = ev[t]; do = (~qm) | isq[i] | (~first); first |= do; new = np.where(do[None, :, None], W[i], h); dw = np.abs(new - h); k = (dw * cost).sum(-1); turn += dw.sum(-1)
            h = new; cb = 1 - h.sum(-1); r = (1 + r) * (1 - k) - 1
        out[t] = r
    return out, turn / (n / 252)

def dd(r):
    v = np.cumprod(1 + np.asarray(r, float), axis=0); return 1 - (v / np.maximum(np.maximum.accumulate(v, axis=0), 1)).min(0)

def january(r, days, bench, first, train0, frac=.5):
    """r [days, combos]; each year pick the best past return among those with past fall <= frac * benchmark's. Returns the chain and the picks."""
    o = pd.Series(0., days); picks = {}; yr = days.year
    for y in range(first, yr.max() + 1):
        m = (yr < y) & (days >= train0); past = r[m]; f = dd(past); lim = frac * dd(bench[m]); g = np.log1p(past.astype(float)).sum(0)
        ok = f <= lim; j = int(np.argmax(np.where(ok, g, -9e9))) if ok.any() else int(np.argmin(f)); picks[y] = j; o[yr == y] = r[yr == y, j]
    return o[o.index.year >= first], picks

def stats(r, cash):
    r = r.dropna(); y = (r.index[-1] - r.index[0]).days / 365.25; x = r - cash.reindex(r.index).fillna(0)
    return dict(cagr=round(((1 + r).prod() ** (1 / y) - 1) * 100, 2), sharpe=round(x.mean() / x.std() * 252 ** .5, 3), dd=round(float(dd(r)) * 100, 1), vol=round(r.std() * 252 ** .5 * 100, 1))

def years(r): return ", ".join(f"{y} {v * 100:.1f}" for y, v in ((1 + r).groupby(r.index.year).prod() - 1).items())
