"""Physical book with real positions: crops on export sales, gas and its shares on storage tightness, commodities on the shares that ship, dig and burn them.
Each January every sleeve keeps the best third of its versions (positive so far, judged at twice the costs, earlier years only). Positions are netted, then paid for."""
import os; os.environ["ESR"] = "all"
import numpy as np, pandas as pd, base as B, net
class Panel:
    """R return per unit of notional held over day t, V daily vol known at t-1, C cost a side, RY rolls a year, G gross notional per unit, F yearly carry charge per unit."""
    def __init__(s, R, V, C, RY, G=None, F=None): s.R, s.V, s.C, s.RY, s.G, s.F = R.fillna(0), V, C.ffill(), RY, (R * 0 + 1).fillna(1) if G is None else G.ffill().fillna(1), pd.Series(0.0, R.columns) if F is None else F
def futures(b): p = b.px.shift(1).abs(); v = (b.vol.shift(1) / p).clip(lower=1e-4); return Panel((b.chg / p).clip(-.4, .4), v, b.cv * v, b.ryr)
def pnl(P, H, k=1.0):
    """H: risk units already lagged. Daily result in risk units, net."""
    tr = ((H / P.V).diff().abs() * P.C).fillna(0) + (H / P.V).abs().fillna(0) * (P.C * 2 * P.RY / 252 + P.F / 252); return (H * P.R / P.V).fillna(0).sum(axis=1) - k * tr.sum(axis=1)
def sleeve(P, S, first, frac=3, judge=2.0, minobs=700, lag=2):
    """S: version -> risk units per market known at the close of t. Returns the lagged, chosen, averaged position and what was chosen."""
    L = {k: f.reindex(columns=P.R.columns).shift(lag) for k, f in S.items()}; past = pd.DataFrame({k: pnl(P, h.fillna(0), judge).where(h.notna().any(axis=1)) for k, h in L.items()}); H = pd.DataFrame(0.0, P.R.index, P.R.columns); pick = {}
    for a in range(first, 2027):
        p = past[:f"{a-1}-12-28"]; p = p.loc[:, p.count() >= minobs]; s = p.mean() / p.std(); g = s[s > 0].nlargest(max(1, int(np.ceil((len(s)) / frac)))).index; pick[a] = list(g); m = H.index.year == a
        for k in g: H.loc[m] += (L[k].loc[m].fillna(0) / p[k].std() / len(g)).to_numpy()
    return H, pick
def scale(P, H, tgt, first):
    """Sleeve at a steady risk: its own last 60 days or so of result, known two days before; until there are 60 days, the size implied by the versions' vol."""
    g = (H * P.R / P.V).fillna(0).sum(axis=1); v = np.sqrt((g[f"{first}":] ** 2).ewm(halflife=60, min_periods=60).mean()).shift(2).reindex(H.index).fillna(.7).clip(lower=.25); return (H / P.V).mul(tgt / np.sqrt(252) / v, axis=0).fillna(0)          # notional weights
def money(P, w, k=1.0): return (w * P.R).sum(axis=1) - k * (w.diff().abs() * P.C + w.abs() * (P.C * 2 * P.RY / 252)).fillna(0).sum(axis=1) - (w.abs() * P.F / 252).sum(axis=1)
def st(y): y = y.dropna(); e = (1 + y).cumprod(); return [100 * (e.iloc[-1] ** (252 / len(y)) - 1), y.std() * 1587, B.sr(y), 100 * (e / e.cummax() - 1).min()]
def sources():
    import t_esr as E, t_gasstk as G
    b1 = E.b; crops = {k: f / 8 for k, f in E.Z.items()}
    bg = G.b; r = {"GAS": (bg.chg.GAS_US / bg.px.GAS_US.shift(1)).clip(-.4, .4)}; v = {"GAS": bg.vol.GAS_US.shift(1) / bg.px.GAS_US.shift(1)}; c = {"GAS": bg.cv.GAS_US * v["GAS"]}; g = {"GAS": r["GAS"] * 0 + 1}
    for k in ("US", "CANADA", "COAL", "PIPES", "USERS", "UTIL"): a, h = G.BK[k]; be = G.beta(a, G.r[h]); x = a - be * G.r[h]; r[k] = x; v[k] = x.ewm(span=60, min_periods=40).std().shift(1); g[k] = 1 + be; c[k] = .0008 * (1 + be)
    r, v, c, g = map(pd.DataFrame, (r, v, c, g)); PG = Panel(r, v, c, pd.Series({q: float(bg.ryr["GAS_US"]) if q == "GAS" else 0 for q in r}), g, pd.Series({q: 0 if q == "GAS" else .01 for q in r})); gas = {(q, s): f.where(v[q].notna()).to_frame(q) for q in r for s, f in G.SG.items()}
    out = dict(crops=(futures(b1), crops, 1998), gas=(PG, gas, 2015), leads=leads()); return out
def currencies():
    """Added risk, not part of the 1x book: the 105 published-fact versions of t_fx6.py."""
    import t_fx6 as X; P = Panel(X.R[X.ALL], X.R[X.ALL].rolling(250, min_periods=100).std().clip(lower=.001).shift(1), pd.DataFrame(np.outer(np.ones(len(X.R)), X.bp0.reindex(X.ALL).fillna(.0008)), X.R.index, X.ALL), pd.Series(0.0, X.ALL)); return P, {k: (X.pos(X.cen(z)) * P.V).shift(-2) for k, z in X.V.items()}, 2003
def leads():
    src = open(net.D.parent / "t_lead.py").read().split("o = pd.DataFrame(rows")[0].replace('if nm != "own trend": B.log("lead_shares", f"{a} to {m} {n}d {nm}", z)', 'KEEP[a, m, n, nm] = f[MK[m]].reindex(columns=L) / len(MK[m])'); ns = {"KEEP": {}}; exec(compile(src, "lead", "exec"), ns); return futures(ns["b"]), {k: f for k, f in ns["KEEP"].items() if k[3] != "own trend"}, 2010
def build(S, tgt=.10, frac=3, judge=2.0, cap=None, lag=2, only=None):
    """Sum of the sleeves live that year, each with the same risk. cap: most gross notional held."""
    o = {}; n = pd.Series(0, pd.RangeIndex(1998, 2027)); use = only or list(S)
    for k in use: n[n.index >= S[k][2]] += 1
    for k in use:
        P, V, a0 = S[k]; H, pick = sleeve(P, V, a0, frac, judge, lag=lag); w = scale(P, H, 1.0, a0); q = pd.Series(w.index.year, w.index).map(tgt / np.sqrt(n.clip(lower=1))).fillna(0); o[k] = (P, w.mul(q, axis=0), pick)
    ix = o[use[0]][1].index
    for k in use[1:]: ix = ix.union(o[k][1].index)
    ix = ix[(ix >= f"{min(S[k][2] for k in use)}-01-01") & (ix.dayofweek < 5)]; gross = sum((w * P.G).abs().sum(axis=1).reindex(ix).ffill(limit=3).fillna(0) for P, w, _ in o.values()); f = (cap / gross).clip(upper=1).fillna(1) if cap else gross * 0 + 1
    o = {k: (P, w.mul(f.reindex(w.index).ffill().fillna(1), axis=0), pk) for k, (P, w, pk) in o.items()}; pay = lambda kk: pd.DataFrame({k: money(P, w, kk).reindex(ix).fillna(0) for k, (P, w, _) in o.items()}); return pay, gross * f, o
if __name__ == "__main__":
    S = sources(); print({k: (len(v[1]), v[2]) for k, v in S.items()}); per = lambda y: [*st(y), *[B.sr(y[a:b]) for a, b in (("1998", "2004"), ("2005", "2014"), ("2015", "2026"), ("2020", "2026"))]]; C = "CAGR vol SR DD 98-04 05-14 15-26 20-26 2xcost noBest gross maxgross".split()
    CU = currencies()
    def line(**k): pay, g, o = build({**S, **({"currencies": CU} if "currencies" in (k.get("only") or []) else {})}, **k); y, y2 = pay(1).sum(axis=1), pay(2).sum(axis=1); yy = (1 + y).groupby(y.index.year).prod() - 1; return y, [*per(y), B.sr(y2), B.sr(y[y.index.year != yy.idxmax()]), g.mean(), g.max()], pay, o
    T = {}; Y = {}
    for n, k in {"book, 10% risk": {}, "book, gross at most 1": dict(cap=1.0), "crops alone": dict(only=["crops"]), "gas alone": dict(only=["gas"]), "leads alone": dict(only=["leads"]), "crops + gas": dict(only=["crops", "gas"]), "best tenth": dict(frac=10), "all positive": dict(frac=1), "judged at 1x": dict(judge=1.0), "a week later": dict(lag=7), "two weeks later": dict(lag=12), "with currencies": dict(only=[*S, "currencies"]), "currencies alone": dict(only=["currencies"])}.items(): Y[n], T[n], *z = line(**k); B.log("phys_book", n, Y[n]); keep = (z if n == "book, 10% risk" else keep)
    print(pd.DataFrame(T, index=C).T.round(2).to_string()); y = Y["book, 10% risk"]; print("by year %", (100 * ((1 + y).groupby(y.index.year).prod() - 1)).round(1).to_dict()); y = Y["book, gross at most 1"]; print("by year 1x %", (100 * ((1 + y).groupby(y.index.year).prod() - 1)).round(1).to_dict())
    d = keep[0](1); print("sleeves correlation", d["2015":].corr().round(2).to_dict()); print("picked 2026", {k: [str(x) for x in v[2][2026]][:8] for k, v in keep[1].items()}); pd.DataFrame(Y).to_parquet(net.D / "phys.parquet")
