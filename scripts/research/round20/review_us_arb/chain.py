"""Rolling proof: every January pick the shield version by Sharpe, and the winter window by growth, on earlier years only.
chain.py <cost multiple> <delay> <past|day>"""
from book import *
def grid(o, charge=1.0, delay=1, zmode="past", vols=(.10, .15, .20)):
    out = {}
    for fc in ("form", "mean3"):
        for tilt, wn in [(0, "five")] + [(t, w) for t in (.005, .01, .02) for w in ("five", "spy200", "cef")]:
            sg = score(o, tilt, wn, fc, zmode=zmode)
            for K in (10, 20):
                b, hc, *_ = slots(sg, o["r"], o["cost"], K, delay=delay, charge=charge)
                for v in vols: out[(fc, K, tilt, wn, v)] = (b, hc, size(b, v, delay))
    return out
sharpe = lambda x: x.mean() / x.std()
def shield_chain(o, g, charge=1.0, first=2006):
    A = pd.DataFrame({k: money(b, hc, o["bill"], z, charge=charge)[0] for k, (b, hc, z) in g.items()}); pk = {}
    for y in range(first, 2027): pk[y] = sharpe(A[A.index.year < y]).idxmax()
    return pd.concat([A[pk[y]][A.index.year == y] for y in pk]), pk, A
def winter_chain(o, g, pk, charge=1.0, levs=(1, 1.5, 2), addcost=.0025, spread=.015):
    """The chosen shield of each year is one stream (first pick for the years before 2006); the window is chosen on its past growth."""
    ix = next(iter(g.values()))[0].index; f = lambda j: pd.concat([g[pk[max(y, min(pk))]][j][ix.year == y] for y in range(ix[0].year, 2027)]); b, hc, z = f(0), f(1), f(2); W2 = {}
    for a in (5, 10, 15, 20):
        for e in ((1, 10), (1, 20), (1, 31), (2, 15)):
            for lv in levs: W2[(a, e, lv)] = money(b, hc, o["bill"], z, lv, window(ix, (12, a), e), charge, addcost, spread)[0]
    W2 = pd.DataFrame(W2); wk = {y: np.log1p(W2[W2.index.year < y]).sum().idxmax() for y in range(2006, 2027)}
    return pd.concat([W2[wk[y]][W2.index.year == y] for y in wk]), wk, W2, (b, hc, z)
if __name__ == "__main__":
    ch, dl, zm = float(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; o = inputs(); g = grid(o, ch, dl, zm); s, pk, A = shield_chain(o, g, ch); w, wk, W2, parts = winter_chain(o, g, pk, ch)
    pd.to_pickle(dict(s=s, pk=pk, A=A, w=w, wk=wk, W2=W2, parts=parts), W / f"data/chain_{ch:g}_{dl}_{zm}.pkl")
    print(ch, dl, zm, "SHIELD", {k: float(v) for k, v in stats(s).items()}, years(s)); print("  all versions mean", {k: float(v) for k, v in stats(A.mean(axis=1)["2006":]).items()}, "version cagr spread", (100 * ((1 + A["2006":]).prod() ** (252 / len(A["2006":])) - 1)).describe()[["min", "25%", "50%", "75%", "max"]].round(1).to_list())
    print("  picks", {y: "/".join(map(str, k)) for y, k in pk.items() if y % 4 == 2}); print("WINTER", {k: float(v) for k, v in stats(w).items()}, years(w)); print("  window picks", {y: f"{k[0]}-{k[1]}-{k[2]}" for y, k in wk.items()})
