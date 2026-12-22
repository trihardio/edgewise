"""Rolling proof of the volatility-regime book: each January choose rule and parameters from earlier days only, trade the year, chain.
python roll.py T|M [cost multiplier]"""
from book import *
SELL = ["-STD", "-STDh", "IB", "IBh", "IC", "-P25"]; BUY = [("STD", 28), ("STD", 14), ("STG25", 28), ("STDh", 28), ("CP", 28)]
QS = (.4, .5, .6); WS = (180, 365)
def legs(nm, up):
    if nm == "CP": return STR["C50"] if up >= 2 else STR["P50"]
    if nm in HI: return STR[HI[nm][0]]
    return STR[nm.rstrip("h")]
def build(eng, cm=1.0, SG=None, only=None):
    """dict candidate -> daily series; candidate = (side, struct, T, q, w)."""
    SG = SG or {c: signals(c) for c in ("BTC", "ETH")}; U = {}; X = {}
    for c, D in SG.items():
        fr = np.where((D.index.dayofweek == 4) & D.p180.notna())[0]
        for nm, T in [(s, t) for s in SELL for t in (7, 14)] + BUY:
            U[c, nm, T] = {i: series(c, [i], T, legs(nm, D.up.iloc[i]), nm.endswith("h"), eng, hm=cm, fm=cm)[0].to_numpy() for i in fr}
        for side, L in (("hi", [(s, t) for s in SELL for t in (7, 14)]), ("lo", BUY)):
            for nm, T in L:
                for q in QS:
                    for w in WS:
                        if only and (side, nm, T, q, w) not in only: continue
                        p = D[f"p{w}"].to_numpy(); r = .5 * sum((U[c, nm, T][i] for i in fr if np.isfinite(p[i]) and (p[i] >= q if side == "hi" else p[i] < q)), np.zeros(len(D)))
                        k = (side, nm, T, q, w); X[k] = X.get(k, 0) + pd.Series(r, D.index)
    return pd.DataFrame(X), SG
def sharpe(r): return r.mean() / (r.std() + 1e-9)
def chain(X, first, start, end="2026-12-21"):
    out = {"pick": [], "ens": [], "pick_hi": [], "ens_hi": []}; P = {}
    for y in range(first, 2027):
        past = X.loc[start:str(y - 1)]; now = X.loc[str(y)].loc[:end]; hs = [k for k in X if k[0] == "hi"]; ls = [k for k in X if k[0] == "lo"]; s = sharpe(past)
        h, l = s[hs].idxmax(), s[ls].idxmax(); P[y] = (h[1:], l[1:]); lo = now[l] if s[l] > 0 else 0 * now[l]
        out["pick_hi"].append(now[h]); out["pick"].append(now[h] + lo); g = [k for k in hs if s[k] > 0]; gl = [k for k in ls if s[k] > 0]
        a = now[g].mean(axis=1) if g else 0 * now[h]; b = now[gl].mean(axis=1) if gl else 0 * now[h]; out["ens_hi"].append(a); out["ens"].append(a + b)
    return {k: pd.concat(v) for k, v in out.items()}, P
if __name__ == "__main__":
    eng = sys.argv[1]; cm = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; X, SG = build(eng, cm); X.columns = X.columns.to_flat_index(); X.to_pickle(H / f"data/X_{eng}_{cm:g}.pkl")
    start = "2019-07-01" if eng == "T" else "2021-07-01"; print("candidates", X.shape[1])
    r, P = chain(X, 2021 if eng == "T" else 2023, start)
    for k, v in r.items(): print(f"{k:8s}", " ".join(f"{a}={b}" for a, b in st(v).items()), "|", yr(v))
    for y, p in P.items(): print(y, p)
