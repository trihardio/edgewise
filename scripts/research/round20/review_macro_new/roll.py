"""Yearly choice and the combined book. Everything in one table of real notional weights, costs on the net trade."""
from parts import *
FIRST = {"crops": 1998, "gas": 2015, "leads": 2010}
def lever(y, target=.10, hl=60): 
    v = np.sqrt((y ** 2).ewm(halflife=hl, min_periods=60).mean()) * ANN; v = v.where(v > 1e-6); v = v.clip(lower=.3 * v.expanding(60).median()); return (target / v).shift(2)
def versions(crop=None, gas_rel=6):
    """name -> (part, weight table in legs)"""
    V = {}
    for k, f in (crop if crop is not None else crop_features()).items(): V["crops", k] = size(f["1994":].reindex(DAYS)).reindex(DAYS).fillna(0)
    S = gas_signals(gas_rel); legs, beta = gas_legs()
    for k, f in S.items():
        for i in ["GAS_US"] + list(BASK): V["gas", f"{k}|{i}"] = gasW(f, i, legs, beta).reindex(DAYS).fillna(0)
    for k, f in leads().items(): V["leads", k] = size(f).reindex(DAYS).fillna(0)
    return V, legs
def pnl(W, legs, part, k): return runleg(W, legs, k) if part == "gas" else run(W, k)
ALLC = None
def allcost(cols):
    f = [c for c in cols if c in META.index]; s = [c for c in cols if c not in META.index]
    c, ry = futcost(f); hold = c * (2 * ry / 252); 
    for x in s: c[x] = .0008; hold[x] = 0.
    return c[cols], hold[cols], s
def allret(cols, legs): return pd.DataFrame({c: (R0.reindex(DAYS)[c] if c in META.index else legs[c]) for c in cols})
def book_pnl(W, legs, k=1., lag=2):
    cols = list(W); r = allret(cols, legs); c, hold, s = allcost(cols); h = W.shift(lag).fillna(0)
    return (h * r.fillna(0)).sum(axis=1) - k * ((h.diff().abs() * c).sum(axis=1) + (h.abs() * hold).sum(axis=1)) - (-h[s]).clip(lower=0).sum(axis=1) * .01 / 252
def choose(V, legs, first=FIRST, frac=3, judge=2., minobs=400):
    P = {p: {} for p in first}; info = {}
    P2 = {k: pnl(W, legs, k[0], judge) for k, W in V.items()}; Q = {k: (W, lever(pnl(W, legs, k[0], 1.))) for k, W in V.items()}
    out = {}
    for part, y0 in first.items():
        ks = [k for k in V if k[0] == part]; cols = sorted({c for k in ks for c in V[k]}); T = pd.DataFrame(0., DAYS, cols)
        for yr in range(y0, 2027):
            m = DAYS.year == yr; sc = {}
            for k in ks:
                z = P2[k][:f"{yr-1}-12-28"]; z = z[z.ne(0).cumsum() > 0]
                if len(z) >= minobs: sc[k] = sr(z)
            top = [k for k in sorted(sc, key=sc.get, reverse=True)[:max(1, round(len(sc) / frac))] if sc[k] > 0]; info[part, yr] = top
            for k in top:
                W, l = Q[k]; T.loc[m, W.columns] += W[m].mul(l[m], axis=0).fillna(0) / len(top)
        out[part] = T
    return out, info
def combine(parts, legs, target=.10, cap=1.0):
    Z = {}
    for p, T in parts.items(): Z[p] = T.mul(lever(book_pnl(T, legs)).clip(upper=20), axis=0).fillna(0)
    cols = sorted({c for T in Z.values() for c in T}); live = pd.DataFrame({p: (T != 0).any(axis=1) for p, T in Z.items()}).sum(axis=1).clip(lower=1)
    B = sum(T.reindex(columns=cols, fill_value=0.) for T in Z.values()).div(live, axis=0)
    B = B.mul(lever(book_pnl(B, legs), target).clip(upper=20), axis=0).fillna(0)
    g = B.abs().sum(axis=1); return B, (B.div((g / cap).clip(lower=1), axis=0) if cap else B)
def yearly(y): return " ".join(f"{a%100:02d}:{100*((1+b).prod()-1):.0f}" for a, b in y.groupby(y.index.year))
if __name__ == "__main__":
    V, legs = versions(); P, info = choose(V, legs); B10, B1 = combine(P, legs)
    for n, W in {"risk10": B10, "1x": B1}.items():
        for k in (1, 2): y = book_pnl(W, legs, k)["1998":]; print(n, k, stat(y), "gross", round(W["1998":].abs().sum(axis=1).mean(), 2)); 
    y = book_pnl(B1, legs)["1998":]; print(yearly(y))
    for p in P: a = combine({p: P[p]}, legs)[1]; z = book_pnl(a, legs)[str(FIRST[p]):]; print(p, stat(z), "2x", round(sr(book_pnl(a, legs, 2)[str(FIRST[p]):]), 2), yearly(z))
    lab = pd.read_csv(H_ := D.parent.parent / "macro_new/returns_physical_book.csv", parse_dates=["date"]).set_index("date").ret; print("corr with lab", round(y.corr(lab), 3), "lab", stat(lab))
    print("since 2015", round(sr(y["2015":]), 2), "98-04", round(sr(y[:"2004"]), 2)); y.rename("ret").to_csv(D / "mine_v0.csv")
    for q in (("crops", 2010), ("gas", 2018), ("leads", 2018)): print(q, [k[1] for k in info[q]][:14])
