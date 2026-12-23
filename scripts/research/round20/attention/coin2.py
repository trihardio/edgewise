"""Coins: (a) attention the price does not explain, (b) attention as a clock for BTC, ETH and an equal-weight alt basket."""
from lib2 import *
from coin1 import feats, panelise, V, P, L, idx
c = P.c; lr = np.log(c.where(c > 0)).diff(); r1, r7, r28 = lr, lr.rolling(7).sum(), lr.rolling(28).sum(); q1, q7 = np.log(P.qv.where(P.qv > 0) / P.med), np.log(P.qv.rolling(7).mean() / P.med)
F = panelise(feats(V)); u = P.uni(400); S0 = "2020-07-01"; res = {}
def run(nm, S, H, k=1, q=.25, iv=True):
    T = L.hold(L.fifths(P, S, q=q, iv=iv, min_names=10), H); return L.pnl(P, T, k=k)[S0:]
for k in ("a1", "a3", "a7", "a28", "yoy"):
    x = F[k].where(u); e = resid(x, [r1, r7, r28, r1.abs(), r7.abs(), q1, q7]); lo = x.where(r7.abs() < 1.0 * P.vol * 7 ** .5)
    for tag, y in (("res", e), ("quiet", lo)):
        for H in (1, 3, 7, 14): res[f"{k}_{tag}_{H}"] = r = run(k, y, H); g = L.stat(run(k, y, H, 0))["sr"]; s = show(f"{k}_{tag}_{H} gross{g:5.2f}", r, 365, "coin_wiki_xs")
for nm, y in (("mom7", r7), ("mom28", r28), ("mom28 same names", r28.where(F["a7"].notna()))): show(nm, run(nm, y.where(u & F["a7"].notna()), 7), 365)
# clock
A = {"btc": V["BTC"], "crypto": V["_CRYPTO"], "coinbase": V["_COINBASE"], "bubble": V["_BUBBLE"], "chain": V["_BLOCKCHAIN"], "satoshi": V["_SATOSHI"], "sumcoins": V[[c for c in V if not c.startswith("_")]].sum(axis=1)}
n = P.net.where(P.uni(60)); alts = n.drop(columns=[c for c in n if "BTCUSDT" in c or "ETHUSDT" in c]).mean(axis=1).fillna(0); tg = {"BTC": P.net["binance:BTCUSDT"], "ETH": P.net["binance:ETHUSDT"], "ALT": alts}
for t, r in tg.items(): show("hold " + t, r[S0:], 365)
M = {}
for an, v in A.items():
    for f, s in ((3, 28), (7, 28), (7, 56), (14, 90), (28, 182)):
        z = (v.rolling(f).mean() / v.rolling(s).mean()).reindex(idx); z.index = P.idx; on = (z > 1).astype(float)
        for t, r in tg.items():
            for d, w in (("up", on), ("dn", 1 - on)):
                w1 = w.shift(1).fillna(0); cost = w1.diff().abs().fillna(0) * (7e-4 if t != "ALT" else 1.5e-3); M[f"{t} {an} {f}/{s} {d}"] = (w1 * r - cost)[S0:]
D = pd.DataFrame(M); s = pd.Series({k: log("coin_wiki_clock", k, D[k], 365)["sr"] for k in D}); 
for t in tg: print(t, s[[k for k in s.index if k.startswith(t)]].sort_values(ascending=False).round(2).head(6).to_dict(), "median up", round(s[[k for k in s.index if k.startswith(t) and k.endswith("up")]].median(), 2), "dn", round(s[[k for k in s.index if k.startswith(t) and k.endswith("dn")]].median(), 2)); b = s[[k for k in s.index if k.startswith(t)]].idxmax(); show(b, D[b], 365); x, nm = roll_pick(D[[k for k in D if k.startswith(t)]], 2022, 365); show("rolling " + t, x, 365); print(nm)
