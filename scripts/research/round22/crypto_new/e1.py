"""New perp venues: does a coin that Binance already trades fall behind after Hyperliquid or Kraken Futures lists its perp? Entry at the open two days after the first candle's day begins."""
from base import *
P = Pan("2021-12-01"); U = P.uni(100); hl = pd.read_parquet(D / "hl_first.parquet"); ev = [("Hyperliquid", c[1:] if c[0] == "k" and c[1:].isupper() else c, d.normalize()) for c, d in zip(hl.coin, hl["first"])]
for f in sorted((D / "kr").glob("*.parquet")):
    x = pd.read_parquet(f, columns=["vol"]); x = x[x.vol > 0]
    if len(x): ev.append(("Kraken", f.stem, x.index[0]))
e = pd.DataFrame(ev, columns=["v", "c", "d"]); n = e.groupby(["v", "d"]).c.transform("size"); e["batch"] = n; col = {c: i for i, c in reversed(list(enumerate(P.coin)))}
mk = np.array([np.nanmean(np.where(U[t], P.ret[t] - P.fp[t], np.nan)) for t in range(len(P.idx))]); rows = []
for v, c, d, b in e.itertuples(index=False):
    if c not in col: continue
    i = col[c]; t = P.idx.searchsorted(d) + 1
    if t + 28 >= len(P.idx) or t < 40 or P.age1[t, i] < 30 or not P.med1[t, i] > 2e6: continue
    ab = lambda a, z: float(np.nansum(P.ret[a:z, i] - P.fp[a:z, i] - mk[a:z])); rows.append((v, c, d, b, ab(t - 8, t - 1), *(ab(t, t + h) - 2 * P.side[i] * 0 for h in (1, 3, 7, 14, 28)), P.side[i]))
r = pd.DataFrame(rows, columns="v c d batch before7 h1 h3 h7 h14 h28 side".split()); r.to_parquet(D / "e1.parquet"); hs = ["before7", "h1", "h3", "h7", "h14", "h28"]
def show(q, nm): g = q.groupby("d")[hs].mean(); print(f"{nm:28s} events {len(q)} days {len(g)} " + " ".join(f"{h} {100*g[h].mean():.1f}% (t {g[h].mean()/g[h].std()*len(g)**.5:.1f})" for h in hs))
for v, q in r.groupby("v"):
    show(q, v); show(q[q.batch <= 3], v + ", not in a batch")
    for y, w in q.groupby(q.d.dt.year): show(w, f"  {v} {y}")
