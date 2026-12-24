"""Claim 2 rebuilt: Weekend Snapback 2 (late entry), from the description only."""
import itertools
from panel import *
from c1_snapback import stat
P = load(); m = meta(); eq = [s for s in P["o"].columns if m.underlyingType.get(s) == "EQUITY"]; ix = P["o"].index
O, C, Q, F, H, L = (P[k][eq].to_numpy() for k in ("o", "c", "qv", "fund", "h", "l")); F = np.nan_to_num(F); OF = P["o"][eq].ffill().to_numpy(); AV = (O+H+L+C)/4; AF = pd.DataFrame(AV).ffill().to_numpy()
CF = np.vstack([np.zeros(F.shape[1]), np.cumsum(F, 0)]); SY = np.array(eq); at = {t: i for i, t in enumerate(ix)}
HOL = pd.to_datetime(["2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07", "2026-11-26", "2026-12-25"])
td = [d for d in pd.bdate_range("2026-01-02", "2026-12-22") if d not in HOL]
BR = [(a, b) for a, b in zip(td, td[1:]) if (b-a).days > 1]
btc = pd.read_parquet(ROOT/"round22/wildcard/data/btc_1h.parquet")
def btcopen():
    b = btc.copy()
    b.index = pd.to_datetime(b.t, utc=True) if b.t.dtype.kind == "M" else pd.to_datetime(b.t, unit="ms", utc=True)
    return b.o.astype(float).reindex(ix).to_numpy()
BO = btcopen()
def beta(i, days=60, step=1, minobs=200):
    a = np.arange(max(0, i-days*24), i+1, step); lb = np.diff(np.log(BO[a])); lo = np.diff(np.log(O[a]), axis=0); out = np.zeros(O.shape[1])
    for j in range(O.shape[1]):
        k = np.isfinite(lb) & np.isfinite(lo[:, j])
        if k.sum() >= minobs//step: out[j] = np.cov(lb[k], lo[k, j])[0, 1]/lb[k].var(ddof=1)
    return out
def run(x=.01, hs=19, he=3, filt=True, cost=.002, minv=1e6, delay=1, minobs=200, step=1, full=False, names=None, sgn=1, maxv=None, rel=True, fund=True, fill=None, _b={}):
    rows, tr = {}, []
    for a, b in BR:
        ir, i, ie = (at.get(pd.Timestamp(t, tz="UTC")) for t in (a+pd.Timedelta(hours=21), b+pd.Timedelta(hours=hs-24), b+pd.Timedelta(hours=he)))
        if None in (ir, i, ie) : continue
        v = Q[max(0, ir-336):ir]; mv = np.nansum(v, 0)/14 if full else np.nanmean(np.where(np.isfinite(v), v, np.nan), 0)*24
        ok = np.isfinite(O[ir]) & np.isfinite(O[i]) & (mv > minv)
        if names is not None: ok &= names
        if maxv: ok &= mv < maxv
        if ok.sum() < 8: continue
        mo = np.where(ok, O[i]/O[ir]-1, np.nan); z = mo-np.nanmedian(mo) if rel else mo; go = np.isfinite(z) & (np.abs(z) > x)
        if filt:
            key = (ir, minobs, step)
            if key not in _b: _b[key] = beta(ir, step=step, minobs=minobs)
            with np.errstate(all="ignore"): go &= ~(_b[key]*(BO[i]/BO[ir]-1)/mo > .2)
        k = np.where(go & np.isfinite(O[i+delay]))[0]; w = min(.1, 1/max(1, len(k))); e = i+delay; tot = 0
        p = O[e, k]; s = -np.sign(z[k])*sgn
        if fill == "worst": p = np.where(s > 0, H[e, k], L[e, k])
        if fill == "avg": p = AV[e, k]
        g = (AF if fill == "avg" else OF)[ie, k]/p; f = (CF[ie+1, k]-CF[e+1, k]) if fund else 0; r = s*(g-1)-s*f-cost*(1+g); tot = w*r.sum()
        rows[b] = tot; tr += [(b, SY[q], s[n], p[n], z[q], w, r[n], Q[e, q], mv[q]) for n, q in enumerate(k)]
    return pd.Series(rows, dtype=float), pd.DataFrame(tr, columns="brk sym side p z w r qh dv".split())
GRID = list(itertools.product([.005, .01, .015, .02, .03], [11, 15, 19, 21], [1, 2, 3, 4, 6], [True, False]))
def grid(**k): return pd.DataFrame({g: run(x=g[0], hs=g[1], he=g[2], filt=g[3], **k)[0] for g in GRID})
def roll(G, top=5, warm=6):
    out, pk = {}, {}
    for k in range(warm, len(G)):
        p = G.iloc[:k]; s = (p.mean()/p.std(ddof=1)).replace([np.inf, -np.inf], np.nan).fillna(-9); b = s.sort_values(ascending=False, kind="stable").index[:top]
        out[G.index[k]] = G.iloc[k][b].mean(); pk[G.index[k]] = list(b)
    return pd.Series(out), pk
if __name__ == "__main__":
    print("btc cols", list(btc.columns)[:6], "nan", int(np.isnan(BO).sum()), "breaks", len(BR), "equity names", len(eq))
    r, t = run(); print("simple all", stat(r), "first", r.index[0], "trades", len(t), "win", round(100*(t.r > 0).mean()), "w/l bp", round(1e4*t.r[t.r > 0].mean()), round(1e4*t.r[t.r <= 0].mean()), "worst", round(100*t.r.min(), 1))
    G = grid(); G.to_pickle(OUT/"c2_grid.pkl"); t.to_parquet(OUT/"c2_trades.parquet"); R, pk = roll(G); print("roll", stat(R), "first", R.index[0]); print("simple same", stat(r.loc[R.index]))
    print((100*R.groupby(R.index.to_period("M").astype(str)).apply(lambda x: (1+x).prod()-1)).round(1).to_dict()); print("last picks", pk[R.index[-1]])
    for nm, k in {"no filter": dict(filt=False), "delay0": dict(delay=0), "delay2": dict(delay=2), "beta daily": dict(step=24, minobs=480), "full vol": dict(full=True), "cost.4": dict(cost=.004), "raw": dict(rel=False)}.items():
        q, u = run(**k); print(nm, stat(q.loc[q.index.isin(R.index)]), len(u))
    for c in (.001, .004): print("roll cost", c, stat(roll(grid(cost=c))[0]))
