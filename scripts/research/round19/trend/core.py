"""Majors trend: BTC, ETH spot long / cash, or short through the perp in downtrends. Grid + rolling."""
from lab import *
S = Mkt("spotx"); Q = Mkt("perp")
fa = Q.P["fund"][["binance:BTCUSDT", "binance:ETHUSDT"]].reindex(S.idx).fillna(0); fa.columns = ["BTCUSDT", "ETHUSDT"]
o, c, h, l = (S.P[k][["BTCUSDT", "ETHUSDT"]] for k in ("open", "close", "high", "low"))
r = (o.shift(-1) / o - 1).fillna(c / o - 1).fillna(0)
v = (np.log(c).diff().rolling(30, min_periods=20).std() * 365**.5)
def state(kind, n):
    if kind == "ma": return np.sign(c / c.rolling(n, min_periods=n).mean() - 1)
    if kind == "mom": return np.sign(c / c.shift(n) - 1)
    if kind == "don":                                                    # long after an n-day high until an n/2-day low, mirrored short
        x = pd.DataFrame(np.nan, c.index, c.columns); m = max(n // 2, 5)
        up, dn = c > h.shift(1).rolling(n).max(), c < l.shift(1).rolling(n).min(); xl, xs = c < l.shift(1).rolling(m).min(), c > h.shift(1).rolling(m).max()
        for a in c:
            s = 0; out = np.zeros(len(c))
            for i, (u, d_, e, f) in enumerate(zip(up[a], dn[a], xl[a], xs[a])):
                if s > 0 and e: s = 0
                if s < 0 and f: s = 0
                if u: s = 1
                if d_: s = -1
                out[i] = s
            x[a] = out
        return x
def fam(kind, ns): return sum(state(kind, n).fillna(0) for n in ns) / len(ns)
SETS = {"20": (20,), "50": (50,), "100": (100,), "150": (150,), "200": (200,), "fast": (10, 20, 40), "mid": (30, 60, 90), "slow": (100, 150, 200), "all": (10, 20, 50, 100, 200)}
def weights(kind, ns, short, coins, tgt, step):
    s = FA[kind, ns]; s = s.clip(lower=0) + short * s.clip(upper=0); w = s * {"btc": (1, 0), "eth": (0, 1), "both": (.5, .5)}[coins]
    if tgt: w = w * (tgt / v).clip(upper=1).fillna(0)
    if step == "in": w = (w * 4).round() / 4                             # quarter steps: fewer small trades
    return w
def pnl(w, k=1., cost=.0012):
    w = w.shift(1).fillna(0); d = w.diff().abs().fillna(0); return (w * r).sum(axis=1) + (w.clip(upper=0).abs() * fa).sum(axis=1) - k * cost * d.sum(axis=1)
FA = {(a, b): fam(a, SETS[b]) for a in ("ma", "mom", "don") for b in SETS}
G = [dict(kind=a, ns=b, short=s, coins=k, tgt=t, step=q) for (a, b) in FA for s in (0, .5, 1) for k in ("btc", "eth", "both") for t in (0, .4, .6) for q in ("", "in")]
if __name__ == "__main__":
    D = pd.DataFrame({i: pnl(weights(**g)) for i, g in enumerate(G)}); m = pd.DataFrame(G); D.astype(np.float32).rename(columns=str).to_parquet("data/sw_core.parquet"); m.to_pickle("data/sw_core.pkl")
    st = [stat(D[i]) for i in D]; log("majors core", [(str(g), s, years(D[i])) for i, (g, s) in enumerate(zip(G, st))]); m["sr"] = [s["sr"] for s in st]
    print(len(G), "equal weight", {k: round(float(x), 2) for k, x in stat(D["2020":].mean(axis=1)).items()}, years(D["2020":].mean(axis=1)))
    for how in ("mar", "sharpe", "cagr"):
        for k in (1, 20, 100):
            x, p = rolling(D, 2020, k=k, how=how); print(how, k, {a: round(float(b), 2) for a, b in stat(x).items()}, years(x))
    Y = (np.exp(np.log1p(D).groupby(D.index.year).sum()) - 1) * 100
    for ax in "kind ns short coins tgt step".split():
        for vv, g in m.groupby(ax): print(f"{ax}={vv!s:6} sr {g.sr.median():.2f}", " ".join(f"{str(y)[2:]}:{Y.loc[y, g.index].median():+.0f}" for y in Y.index))
