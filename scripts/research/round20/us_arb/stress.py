"""Luck checks, crisis spreads and dead funds for the Snapback Shield. One fixed setting (the January 2027 pick): ens, 10 funds, tilt 1%, mean gate, 20% volatility cap."""
from chain import *
def one(sig, Rx=R, C=None, t=.20, K=10, mult=1.0, B=Bf, kap=.01, start=s0):
    C = p["C"].astype("f8") if C is None else C; s = sig - np.nan_to_num(B - 1) * (gm.to_numpy()[:, None] * kap); xx, w, cd = book(s, Rx, C, K, 2, start, mult=mult); xx = pd.Series(xx, ix); return sized(xx, w, [], None, None, t, 40, 1.0, fund_cost=.0025 * mult)[0], xx
if __name__ == "__main__":
    e = np.where(elig, ens, np.nan); y, raw = one(e); show("fixed setting", y)
    for q in (.10, .15): show(f"  volatility cap {q}", one(e, t=q)[0])
    C = p["C"].astype("f8"); cr = 1 + 2 * G["vol20"].to_numpy()[:, None]; show("spreads x3 in rough months", one(e, C=C * cr)[0]); cr = 1 + 4 * G["vol20"].to_numpy()[:, None]; show("spreads x5 in rough months", one(e, C=C * cr)[0])
    cp = np.clip(R, -.05, .05); show("daily moves capped at 5%", one(e, Rx=cp)[0])
    print("-- the same shield on things with no fund choice"); show("average fund, sized", sized(avg, None, [], None, None, .20, 40, 1.0)[0]); y2 = sized(avg, None, [], None, None, .10, 40, 1.0)[0]; show("average fund, sized 10%", y2); show("SPY sized 10%", sized(E.SPY.fillna(0), None, [], None, None, .10, 40, 1.0, fund_cost=.0005)[0])
    show("SPY, cash when gates on", (E.SPY.fillna(0) * (1 - gm.shift(1).fillna(0)) + BIL * gm.shift(1).fillna(0)))
    g = np.random.default_rng(3); a, b = [], []
    for i in range(25):
        pm = g.permutation(R.shape[1]); a.append(st(one(np.where(elig, ens[:, pm], np.nan))[0]["2006":]))                      # forecasts of another fund, same turnover rule
        nz = np.repeat(g.normal(0, .01, (T // 63 + 1, R.shape[1])), 63, 0)[:T]; b.append(st(one(np.where(elig, nz, np.nan))[0]["2006":]))     # random funds redrawn each quarter, tilt kept
    for n, l in (("shuffled forecasts", a), ("random funds each quarter + tilt", b)): l = pd.DataFrame(l); print(f"{n}: median {l.cagr.median():.1f}% best {l.cagr.max():.1f}% | Sharpe median {l.sr.median():.2f} best {l.sr.max():.2f} | dd median {l.dd.median():.0f}")
    print("-- dead funds, price-only twin, 2011 on"); Pd, I = pd.read_pickle(R19 / "wildcard/data/cef_dead.pkl"); m = I.b < pd.Timestamp("2026-10-01"); Pd = Pd.loc[:, m.to_numpy()]; I = I[m]
    k = ~I.de.str.contains(r"COM STK|\bUT\b|SER\b|MTG|MORTG|RESIDENTIAL|CREDIT INC|CAPITAL|ENERGY TR|ROYALTY|LENDING|FINANC|TRANSPORT|PARTNERS|MLP ETN|SOFTWARE|GROUP") & I.de.str.contains(r"\bFD\b|\bFDS\b|FUND|\bTR\b|TRUST|PORTF|PTF"); Pd = Pd.loc[:, k.to_numpy()].reindex(ix)
    al = Pd.ffill().notna() & Pd.bfill().notna(); Pf = Pd.ffill().where(al); r2 = (Pf.pct_change(fill_method=None).clip(-.6, .6) + .07 / 252).where(al); u2 = (Pd.notna().rolling(250, min_periods=60).mean() > .3) & (Pd.notna().rolling(3, min_periods=1).max() > 0) & al
    def twin(rx, ux):
        rx, ux = pd.DataFrame(rx, ix), pd.DataFrame(ux, ix); mk = rx.where(ux.shift(1, fill_value=False)).mean(axis=1).fillna(0); pq = np.zeros(rx.shape); per = ix.to_period("Q")
        for q in per.unique():
            b = np.where(per == q)[0]; a_ = b[0]
            if a_ < 260 or ix[a_].year < 2010: continue
            w = rx.iloc[a_ - 250:a_]; c = np.flatnonzero(((w.notna().sum() > 120) & ux.iloc[a_ - 60:a_].any()).to_numpy()); kk = w.iloc[:, c].sub(mk.iloc[a_ - 250:a_], axis=0).rolling(3).sum().corr().to_numpy(copy=True); np.fill_diagonal(kk, -9); top = np.argsort(-np.nan_to_num(kk, nan=-9), 1)[:, :10]; pq[np.ix_(b, c)] = np.nanmean(rx.iloc[b, c].fillna(0).to_numpy()[:, top], 2)
        cs = (rx.fillna(0) - pq).cumsum(); d = (cs.rolling(60).mean() - cs).where(ux); return (d.sub(d.mean(axis=1), axis=0) * .25).to_numpy()
    def beta(rx):
        r3_ = pd.DataFrame(rx, ix).rolling(3).sum(); c = r3_.mul(a3, axis=0).rolling(250, min_periods=200).mean().sub(r3_.rolling(250, min_periods=200).mean().mul(m1, axis=0)); return (c.div(v, axis=0) * .7 + .3).clip(0, 2.5).shift(1).to_numpy("f4")
    st0 = ix.searchsorted(pd.Timestamp("2011-01-03")); n2 = r2.shape[1]; Ra = np.hstack([R, r2.fillna(0).to_numpy("f4")]); ea = np.hstack([elig, u2.to_numpy()]); Ca = np.hstack([C, np.full((T, n2), .0025)]); ln = [np.where(elig, R, np.nan), np.where(al, r2, np.nan)]
    for nm, rx, ux, cx, rr in (("living only", ln[0], elig, C, R), (f"living + {n2} dead", np.hstack(ln), ea, Ca, Ra)):
        z = one(twin(rx, ux), Rx=rr, C=cx, B=beta(rr), start=st0); show(nm + ", shield", z[0]["2011":], "2011"); show(nm + ", no shield", z[1]["2011":], "2011")
