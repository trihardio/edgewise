"""Rolling books of the calendar clocks. Position on session d = held from the close of d-1 to the close of d; every date is known beforehand."""
import itertools, sys, numpy as np, pandas as pd, cal, warnings; warnings.filterwarnings("ignore")
C, O = cal.load(); C = C["2002-08":]; O = O["2002-08":]; I = C.index; r = cal.rets(C); FEE, BORROW = .0005, .005
fr = pd.read_parquet(cal.D.parents[2] / "round19/us_leverage/data/fred.parquet"); fr.index = pd.DatetimeIndex(fr.index); bill = (fr.DTB3.reindex(I.union(fr.index)).ffill().reindex(I).shift(1) / 100 / 252).fillna(0)
ro = O.apply(lambda s: s.dropna().pct_change().reindex(s.index)).clip(-.6, .6)   # open d-1 to open d
F, B = cal.pos(I)
au = pd.read_parquet(cal.D / "auctions.parquet"); au["d"] = pd.to_datetime(au.auction_date); LA = au[au.security_term.str.match(r"(10|9|30|29)-Year")].d.unique()
last_ok = pd.Series(I.to_period("M") != I[-1].to_period("M"), I)
def net(w, x, fee=1.0, bills=True):
    """w: one column a fund; idle money earns bills, shorts pay borrow and earn no interest on the proceeds"""
    w = w.fillna(0); g = w.abs().sum(axis=1); c = (w - w.shift(1).fillna(0)).abs().sum(axis=1) * FEE * fee
    return (w * x[w.columns].fillna(0)).sum(axis=1) - c - w.clip(upper=0).abs().sum(axis=1) * BORROW / 252 + (bill * (1 - g).clip(lower=0) if bills else 0)
def bond(k, s1, s2, mode):
    w = pd.Series(0., I); w[(B >= -k) & last_ok] = 1.
    if mode == "first": w[(F >= s1) & (F <= s2)] = -1.
    if mode == "auction": a = cal.around(I, LA[(LA >= I[0])], -s2, 0) & (F <= 12); w[a & (w == 0)] = -1.
    return w
BG = {("none", k, 0, 0): bond(k, 0, 0, "none") for k in range(3, 11)} | {("first", k, a, b): bond(k, a, b, "first") for k in range(3, 11) for a in (1, 2, 3) for b in (5, 6, 7, 8)} | {("auction", k, 0, b): bond(k, 0, b, "auction") for k in range(3, 11) for b in (2, 3, 5)}
CT = [c for c in "EEM EFA EWZ EWJ EWG EWU EWC EWA EWW EWH EWT EWY EWS EWM THD EIDO EPHE INDA TUR EZA EPOL ECH EPU MCHI FXI VNM SPY QQQ IWM".split() if c in r]
def sh(x): return x.mean() / x.std() * 252 ** .5 if x.std() > 0 else 0
def st(x, full=True):
    e = (1 + x).cumprod(); y = x.groupby(x.index.year).apply(lambda z: ((1 + z).prod() - 1) * 100); ex = x - bill.reindex(x.index); bst = y.idxmax(); xb = x[x.index.year != bst]
    return f"cagr {(e.iloc[-1] ** (252 / len(e)) - 1) * 100:5.1f} sh {sh(x):.2f} over bills {sh(ex):.2f} dd {-(e / e.cummax() - 1).min() * 100:.1f} | no best year {((1 + xb).prod() ** (252 / len(xb)) - 1) * 100:.1f}" + (" | " + " ".join(f"{str(a)[2:]}:{v:.0f}" for a, v in y.items()) if full else "")
def chain(G, x, start, fee=1.0, pick=1, show=False):
    """each January: the `pick` best versions by Sharpe over bills on all earlier years, equal parts, traded that year"""
    N = pd.DataFrame({k: net(w, x, fee) - bill for k, w in G.items()}); out = []; W = []; log = {}
    for y in range(start, 2027):
        h = N[:f"{y-1}-12-31"]; best = (h.mean() / h.std()).nlargest(pick).index; log[y] = list(best); W.append(sum(G[k] for k in best).loc[str(y)] / pick)
    W = pd.concat(W); w = W.reindex(I).fillna(0); return net(w, x, fee).loc[str(start):], w.loc[str(start):], log
if __name__ == "__main__":
    G = {k: w.to_frame("TLT") for k, w in BG.items()}; print("bond versions", len(G))
    for n, x in (("close", r), ("open", ro)):
        c, w, log = chain(G, x, 2008, pick=1); print(f"TLT clock, best 1, {n}:", st(c)); 
        if n == "close": print("   picks", [f"{y}:{''.join(map(str, v[0]))}" for y, v in log.items()]); c.rename("ret").rename_axis("date").to_csv(cal.D / "b1.csv")
    c, w5, _ = chain(G, r, 2008, pick=10); print("best 10 blended:", st(c)); c2, _, _ = chain(G, r, 2008, fee=2, pick=10); print("  at 2x costs:", st(c2, 0)); c, _, _ = chain(G, r, 2008, fee=1, pick=len(G)); print("all versions blended:", st(c))
    for k in (("none", 7, 0, 0), ("none", 10, 0, 0), ("first", 7, 1, 7), ("first", 5, 1, 5), ("auction", 7, 0, 5)): print(k, st(net(G[k], r)["2008":]))
    print("TLT held", st(r.TLT["2008":].fillna(0))); print("bills", st(bill["2008":], 0))
    print("\nquarter start, rolling best funds and window")
    Q = {(s, a, h): (((F_ := cal.start(I, "Q", a, h))) * 1.).to_frame(s) for s in CT for a in (1,) for h in (5, 10, 15, 20)}
    N = {k: net(w, r).where(r[k[0]].notna()) - bill for k, w in Q.items()}; N = pd.DataFrame(N)
    for top in (1, 3, 5, 10):
        out = []; ws = []; lg = []
        for y in range(2010, 2027):
            h = N[:f"{y-1}-12-31"]; h = h.loc[:, h.count() > 252 * 4]; s = h.mean() / h.std(); s.index = h.columns; b = s.groupby(level=0).idxmax(); b = s[b.values].nlargest(top).index; w = pd.concat([Q[k] for k in b], axis=1).loc[str(y)] / top; ws.append(w); lg.append(f"{str(y)[2:]}:" + "/".join(f"{k[0]}{k[2]}" for k in b[:2]))
        w = pd.concat(ws).reindex(columns=CT).fillna(0).reindex(I).fillna(0); c = net(w, r)["2010":]; print(f"top {top}:", st(c)); print("   open fills:", st(net(w, ro)["2010":], 0), "| 2x cost", st(net(w, r, 2)["2010":], 0), lg[::4]); w.to_parquet(cal.D / f"qw{top}.parquet")
    for s in ("EEM", "SPY", "EWZ", "EIDO"): print(s, "1-15", st(net(Q[(s, 1, 15)], r)["2010":])); print("   held", st(r[s]["2010":].fillna(0), 0))
