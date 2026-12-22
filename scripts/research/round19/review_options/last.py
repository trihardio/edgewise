"""Rolling choice of the signal itself (sign, window, shape), USDC spreads, data checks, corrected returns file."""
from run import *
import run
P = paths(); lo = lambda p: np.clip(2 * (.75 - p), 0, 1); hi = lambda p: np.clip(2 * (p - .25), 0, 1)
def sg(n): return {c: sum(SIG[c][0].rolling(f"{m}D", min_periods=90).rank(pct=True) for m in n) / len(n) for c in O}
SH = {"ramp": lambda p: (lo(p), hi(p)), "hard": lambda p: (p < .5, p >= .5), "flip": lambda p: (hi(p), lo(p)), "on": lambda p: (.5, .5), "buy": lambda p: (1, 0), "sell": lambda p: (0, 1)}
V = {}
for n in ([90], [180], [365], [730], [365, 180]):
    g = sg(n)
    for s, f in SH.items():
        if s in ("on", "buy", "sell") and n != [90]: continue
        V[str(n), s] = book(P, sig=g, w_fun=f, drop=False, y0=2019)[0]
V = pd.DataFrame(V); V.columns = V.columns.to_flat_index(); fp = lambda x: {k: (float(v) if k != "yr" else [float(z) for z in v.values()]) for k, v in stat(x).items()}
print("2019H2 and 2020 (not used by round 14):"); [print("  ", k, fp(V[k]["2019-07":"2020"])) for k in V if k[0] in ("[365, 180]", "[90]")]
o = []; pk = {}
for y in range(2021, 2027): h = V["2019-07":str(y - 1)]; b = (h.mean() / h.std()).idxmax(); pk[y] = b; o.append(V[b][str(y)])
print("rolling choice of", V.shape[1], "signals", fp(pd.concat(o)), pk)
r, t, _ = book(P); y = (1 + r).groupby(r.index.year).prod(); w = r[r.index.year != y.idxmax()]; print("without best year", fp(w)["cagr"], fp(w)["sh"], "Dec 2026", round(100 * ((1 + r["2026-12"]).prod() - 1), 1), "worst day", round(100 * r.min(), 1))
Q = book(paths(cm=2))[0]; print("2x costs without best year", fp(Q[Q.index.year != 2026])["cagr"])
# USDC contracts: live half-spreads 5.5 bp near the money, 6 in the middle, 8 on the wings
def usdc():
    for c in O:
        for q in O[c].itertuples():
            for j, l in enumerate(q.legs): h = (8 if l[9] < .15 else 6 if l[9] < .28 else 5.5) * 1e-4 * {2019: 2, 2020: 1.75, 2021: 1.5, 2022: 1.3, 2023: 1.1}.get(q.fri.year, 1); q.legs[j] = (*l[:5], min(h, .5 * max(l[4], 1e-4)), *l[6:])
usdc(); PU = paths(); print("USDC spreads, any size", fp(book(PU)[0])); import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import size
size.P0 = PU
for e in (3e3, 5e3, 1e4, 25e3): s, n = size.lots(e, {"BTC": .01, "ETH": .1}); print("USDC spreads, account", int(e), float(s["cagr"]), float(s["sh"]), float(s["dd"]))
for c in O:
    X = pd.read_parquet(D / f"delivery_{c}.parquet").delivery["2019-07":]; g = (PERP[c].reindex(X.index) / X - 1).abs(); print(c, "delivery vs perp worst", round(100 * g.max(), 2), "%", "perp hourly jumps >15%", int((PERP[c]["2019-07":].pct_change().abs() > .15).sum()), "Fridays priced", O[c].fri.nunique(), "of 391; structures priced of 13:", round(len(O[c]) / O[c].fri.nunique(), 2))
r.rename("ret").round(8).rename_axis("date").rename(lambda i: i.date()).to_csv(R / "returns_vol_regime_corrected.csv"); print(r.index[0], r.index[-1], len(r))
