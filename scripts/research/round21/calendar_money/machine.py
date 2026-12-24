"""Calendar machine: no hand-picked windows. For each market the average return of every session of the month (or quarter) is learned from
earlier years only; each January the machine takes the sessions that stand out, long or short, and trades them for a year.
Placebo: the same machine on calendars whose month boundaries fall at random places."""
import sys, numpy as np, pandas as pd, cal, warnings; warnings.filterwarnings("ignore")
G = {"bond": "TLT IEF LQD TIP", "us": "SPY QQQ IWM", "em": "EEM EWZ EWY EWT EWH EWM EWW EWS EZA THD EIDO TUR FXI", "dm": "EWJ EWG EWU EWC EWA EFA", "gold": "GLD SLV", "oil": "USO UNG XLE", "usd": "FXE FXB FXA FXY", "credit": "HYG", "vol": "VIXY"}
G = {k: v.split() for k, v in G.items()}
def data():
    C, O = cal.load(); r = cal.rets(C)["1996-04":]; ro = O.apply(lambda s: s.dropna().pct_change().reindex(s.index)).clip(-.6, .6)["1996-04":]; return r[[s for g in G.values() for s in g]], ro[[s for g in G.values() for s in g]]
def slots(idx, quarter, cuts=None):
    """slot number of each session: 1-10 from the start, 11-20 = the last ten; times the month's place in the quarter"""
    p = pd.Series(idx.to_period("M").astype("int64") if cuts is None else cuts, idx); f = p.groupby(p).cumcount().values; b = p.groupby(p).cumcount(ascending=False).values
    s = np.where(b < 10, 19 - b, np.minimum(f, 9)); s = np.where((f < 10) & (f < b), f, s); return s + 20 * (p.values % 3) if quarter else s
def randcuts(n, rng): L = rng.integers(14, 29, n // 14 + 2); c = np.repeat(np.arange(len(L)), L)[:n]; return c + rng.integers(3)
def machine(r, s, start, thr, h, demean):
    """r: vol-scaled group return (n,), s: slots; returns position by day, chosen yearly from the past"""
    n = s.max() + 1; yr = r.index.year; v = r.values; ok = ~np.isnan(v); pos = np.full(len(v), 0.); K = np.exp(-.5 * (np.minimum(np.abs(np.subtract.outer(range(n), range(n))), n - np.abs(np.subtract.outer(range(n), range(n)))) / h) ** 2)
    for y in range(start, 2027):
        k = ok & (yr < y)
        if k.sum() < 252 * 5: continue
        a = v[k] - (v[k].mean() if demean else 0); sm = np.bincount(s[k], a, n); ct = np.bincount(s[k], minlength=n); t = (K @ sm) / np.sqrt((K ** 2) @ ct) / v[k].std(); j = yr == y; pos[j] = np.where(np.abs(t) > thr, np.sign(t), 0)[s[j]]
    return pos
def run(r, start=2008, quarter=(0, 1), thr=(1.5, 2, 2.5), hs=(1, 2), demean=True, cuts=None, longonly=False, fee=.0005, groups=None):
    V = r.rolling(60, min_periods=40).std().shift(1); P = {}
    for g in groups or G:
        z = (r[G[g]] / V[G[g]]).clip(-5, 5).mean(axis=1); q = [machine(z, slots(r.index, qq, cuts), start, t, h, demean) for qq in quarter for t in thr for h in hs]; p = np.mean(q, axis=0); P[g] = np.maximum(p, 0) if longonly else p
    return pd.DataFrame(P, r.index), V
def pnl(P, V, r, fee=.0005, target=.10):
    """each group: equal risk over its funds, about `target` a year when fully on, at most 1x a group; long and short"""
    out = {}
    for g in P:
        f = G[g][0] if g in ("bond", "us", "em", "credit", "vol") else None; fs = [f] if f else G[g]; w = pd.concat([(P[g] * (target / 252 ** .5 / V[s]).clip(upper=1) / len(fs)).where(r[s].notna(), 0) for s in fs], axis=1, keys=fs)
        w = w.where(w.sub(w.shift(1)).abs().gt(.03) | (w == 0)).ffill().fillna(0); c = w.diff().abs().sum(axis=1) * fee; out[g] = (w * r[fs].fillna(0)).sum(axis=1) - c - w.clip(upper=0).abs().sum(axis=1) * .005 / 252
    return pd.DataFrame(out)
sh = lambda x: x.mean() / x.std() * 252 ** .5 if x.std() > 0 else 0
if __name__ == "__main__":
    r, ro = data(); rng = np.random.default_rng(1)
    for lab, kw in (("demeaned, long and short", {}), ("raw, long and short", dict(demean=False)), ("demeaned, long only", dict(longonly=True)), ("month only", dict(quarter=(0,))), ("quarter only", dict(quarter=(1,)))):
        P, V = run(r, **kw); X = pnl(P, V, r)["2008":]; tot = X.mean(axis=1); print(f"\n{lab}: excess sharpe all {sh(tot):.2f}, 2008-16 {sh(tot[:'2016']):.2f}, 2017-26 {sh(tot['2017':]):.2f}; open fills {sh(pnl(P, V, ro)['2008':].mean(axis=1)):.2f}; no cost {sh(pnl(P, V, r, 0)['2008':].mean(axis=1)):.2f}")
        print("  " + " ".join(f"{g}:{sh(X[g]):.2f}/{sh(X[g]['2017':]):.2f}" for g in X), "| share of days on", " ".join(f"{g}:{(P[g]['2008':] != 0).mean():.0%}" for g in P))
    pl = []
    for i in range(40): P, V = run(r, cuts=randcuts(len(r), rng)); X = pnl(P, V, r)["2008":]; pl.append([sh(X.mean(axis=1))] + [sh(X[g]) for g in X])
    pl = pd.DataFrame(pl, columns=["all"] + list(G)); print("\nplacebo calendars (40): mean", pl.mean().round(2).to_dict(), "\n95th", pl.quantile(.95).round(2).to_dict())
