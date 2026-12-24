"""Redo the whole choice (quarterly refits, 4 overlapping) with the signals slid in time against real returns."""
from rebuild import *
Z = pd.read_pickle(D / "rebuild.pkl"); S, al, fut, idx, close = (Z[k] for k in "S allowed fut idx close".split())
rf = (close["^IRX"].reindex(idx).ffill().shift(1) / 100 / 252)["2010":]
def one(T):
    W, _ = choose(T, al, fut, idx, freq="QS", overlap=4); r, _ = book(W, fut, close); return exs(r, rf), exs(r["2019":], rf["2019":]), stats(r)["cagr"]
k = np.isfinite(Z["v"][504].values) & (idx >= "2006-06-01").astype(bool); a0 = np.argmax(k); real = one(S); print("real", real, flush=True)
g = np.random.default_rng(21); o = []
for q in range(200):
    T = S.copy(); T[a0:] = np.roll(S[a0:], int(g.integers(250, len(idx) - a0 - 250)), axis=0); o.append(one(T))
    if q % 50 == 49: x = np.array(o, float); print(q + 1, "median", np.median(x, 0).round(2), "95th", np.quantile(x, .95, 0).round(2), "as good", (x >= np.array(real, float)).mean(0), flush=True)
W, r0 = pd.read_pickle(D / "main.pkl"); w = W.clip(lower=0).round(1)["2009-12-01":]; o = []
for q in range(1000): o.append(exs(book(pd.Series(np.roll(w.values, int(g.integers(250, len(w) - 250))), w.index), fut, close)[0], rf))
print("same weights slid: median", np.median(o), "as good", (np.array(o) >= exs(r0, rf)).mean())
