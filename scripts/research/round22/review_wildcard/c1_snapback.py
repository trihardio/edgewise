"""Claim 1 rebuilt: Weekend Snapback entries (paper rule), every exit hour, rolling choice of three exits."""
import itertools, sys
from panel import *
P = load(); syms = list(P["o"].columns); ix = P["o"].index
O, C, Q, F, L, H = (P[k].to_numpy() for k in ("o", "c", "qv", "fund", "l", "h")); F = np.nan_to_num(F); OF = P["o"].ffill().to_numpy(); AV = (O+H+L+C)/4; AF = pd.DataFrame(AV).ffill().to_numpy()   # AV = average price of the hour
CF = np.vstack([np.zeros(F.shape[1]), np.cumsum(F, 0)])           # CF[i] = funding of stamps < i
sat = [i for i, t in enumerate(ix) if t.dayofweek == 5 and t.hour == 0]
WAYS = [(r, x) for r in (0, 1) for x in (.015, .02, .03, .04, .06)]
CAND = [47, 48, 49, 50, 51, 52, 54, 57, 60, 62, 68]
def entries(delay=0, minq=5e5, names=None, fill="open", minfill=0):
    T = []
    for s0 in sat:
        if s0 - 96 < 0 or s0 + 43 >= len(ix): continue
        v = Q[s0-96:s0]; ok = np.isfinite(O[s0+1]) & (np.isfinite(v).sum(0) >= 90) & (np.nansum(v, 0)/4 >= minq)
        if names is not None: ok &= names
        if ok.sum() == 0: continue
        A = O[s0+1]; held = [set() for _ in WAYS]
        for h in range(3, 44):
            mv = np.where(ok, C[s0+h-1]/A - 1, np.nan); med = np.nanmedian(mv)
            for w, (r, x) in enumerate(WAYS):
                z = mv - med if r else mv; k = np.where(np.isfinite(z) & (np.abs(z) >= x) & (np.abs(mv) < .4))[0]
                for j in k[np.argsort(-np.abs(z[k]), kind="stable")]:
                    if len(held[w]) >= 10: break
                    if j in held[w]: continue
                    i = s0+h+delay; p = O[i, j]
                    if not p > 0: continue
                    side = -np.sign(z[j])
                    if fill == "worst": p = H[i, j] if side > 0 else L[i, j]
                    if fill == "avg": p = AV[i, j]
                    held[w].add(j); T.append((s0, w, j, i, side, p, mv[j], Q[i, j], ok.sum()))
    return pd.DataFrame(T, columns="s0 way j i side p mv qh nok".split())
def pnl(T, e, cost=.002, fund=True, avg=False):
    """Return of each trade when closed at the open of hour s0+e."""
    te = np.minimum(T.s0.to_numpy()+e, len(ix)-1); j = T.j.to_numpy(); px = (AF if avg else OF)[te, j]; g = px/T.p.to_numpy()
    fu = CF[te+1, j] - CF[T.i.to_numpy()+1, j] if fund else 0   # stamps after entry up to and at the exit
    return T.side.to_numpy()*(g-1) - T.side.to_numpy()*fu - np.broadcast_to(cost, len(T))*(1+g)
def weekly(T, exits, **k): return pd.DataFrame({e: pd.Series(pnl(T, e, **k)/100).groupby(T.s0.to_numpy()).sum() for e in exits})
def stat(r, n=52.18):
    r = np.asarray(r, float); e = np.cumprod(1+r); pk = np.maximum.accumulate(np.r_[1, e])[1:]
    return " ".join(f"{k}={v}" for k, v in dict(tot=round(100*(e[-1]-1), 1), cagr=round(100*(e[-1]**(n/len(r))-1), 1), sh=round(r.mean()/r.std(ddof=1)*n**.5, 2), dd=round(100*(1-e/pk).max(), 2), mean=round(1e4*r.mean(), 1), med=round(1e4*np.median(r), 1), win=round(100*(r > 0).mean()), worst=round(100*r.min(), 2), n=len(r)).items())
def roll_top3(W, warm=6, score="sharpe"):
    """From the (warm+1)th weekend: three exit hours with the best past Sharpe, equal parts."""
    out, pick = {}, {}
    for k in range(warm, len(W)):
        p = W.iloc[:k]; s = p.mean()/p.std(ddof=1) if score == "sharpe" else p.mean()
        b = s.sort_values(ascending=False, kind="stable").index[:3]; out[W.index[k]] = W.iloc[k][b].mean(); pick[W.index[k]] = sorted(b)
    return pd.Series(out), pick
def roll_triple(W, warm=6):
    tr = list(itertools.combinations(range(W.shape[1]), 3)); V = np.stack([W.to_numpy()[:, t].mean(1) for t in tr], 1); out, pick = {}, {}
    for k in range(warm, len(W)):
        p = V[:k]; b = np.argmax(p.mean(0)/p.std(0, ddof=1)); out[W.index[k]] = V[k, b]; pick[W.index[k]] = [W.columns[c] for c in tr[b]]
    return pd.Series(out), pick
if __name__ == "__main__":
    T = entries(); T.to_parquet(OUT/"c1_trades.parquet"); W = weekly(T, CAND); W.to_parquet(OUT/"c1_weekly.parquet")
    g = T.groupby("s0"); print("weekends with trades:", len(W), "of", len(sat)); print({str(ix[s])[:10]: (int(a.nok.iloc[0]), len(a), a.j.nunique()) for s, a in g})
    print("weekend mean bp / Sharpe by exit, all:", {e: (round(1e4*W[e].mean(), 1), round(W[e].mean()/W[e].std()*52.18**.5, 2)) for e in CAND})
    r, pk = roll_top3(W); r2, pk2 = roll_triple(W); i39 = r.index
    print("first traded weekend", ix[i39[0]], "n", len(i39)); print("roll top3  ", stat(r)); print("roll triple", stat(r2))
    print("picks:", {str(ix[s])[5:10]: p for s, p in pk.items()})
    for nm, ex in (("paper 47/57/62", [47, 57, 62]), ("fixed 49/51/52", [49, 51, 52])): print(nm, stat(W.loc[i39, ex].mean(1)))
    d = r - W.loc[i39, [47, 57, 62]].mean(1); print("diff bp", round(1e4*d.mean(), 1), "t", round(d.mean()/d.std(ddof=1)*len(d)**.5, 2))
    print("by month", (100*r.groupby(ix[[s+50 for s in r.index]].tz_localize(None).to_period("M").astype(str)).apply(lambda x: (1+x).prod()-1)).round(1).to_dict())
    for c in (.0015, .003, .004): 
        w = weekly(T, CAND, cost=c); print("cost", c, stat(roll_top3(w)[0]), "paper", stat(w.loc[i39, [47, 57, 62]].mean(1)))
