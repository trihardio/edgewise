"""luck2.py <seed0> <n>: IDX with smoothing (add 3 a day, least 3 views a day), another name's attention; own list kept."""
import sys
from joint import *
import i1
Vn, Vo = (views([AT / f"wiki_idx_{l}{o}.parquet" for l in ("id", "en")]).fillna(0) for o in ("", "_old"))
def M(v, c=3, lv=3):
    s3, m28 = v.rolling(3).sum(), v.rolling(28).mean(); live = m28 >= lv; X = {"a3": np.log((s3 + 3 * c) / (sum(s3.shift(7 * k) for k in range(1, 9)) / 8 + 3 * c)), "a28": np.log((m28 + c) / (v.rolling(84).mean().shift(28) + c)), "yoy28": np.log((m28 + c) / (m28.shift(364) + c))}
    return {k: x.where(live).reindex(i1.D).reindex(columns=i1.N) for k, x in X.items()}
A, B = M(Vn), M(Vo); S1, S0 = slice("2016-07", None), slice("2008-07", "2013-08"); out = {}
def go(X, sl, seed):
    u = i1.liq & X["a3"].notna()
    if seed is not None:   # inside each day the list's own values change hands: every name takes one other name's history, gaps filled with the middle
        c = np.flatnonzero(X["a3"].notna().any().to_numpy()); q = np.arange(len(i1.N)); q[c] = np.random.default_rng(seed).permutation(c); X = {k: pd.DataFrame(x.to_numpy()[:, q], x.index, x.columns) for k, x in X.items()}
    R = {k: x.where(u).rank(axis=1, pct=True) for k, x in X.items()}; R["mix"] = (R["a3"].fillna(.5) + R["a28"].fillna(.5) + R["yoy28"].fillna(.5)) / 3; return i1.grid({k: x.where(u) for k, x in R.items()})[sl]
f = lambda G: round(float(G.apply(lambda v: st(v)["sr"]).mean()), 2); s0, n = int(sys.argv[1]), int(sys.argv[2])
for s in ([None] if s0 == 0 else []) + list(range(s0, s0 + n)): G, Go = go(A, S1, s), go(B, S0, s); x = chain(G, 2019, pre=Go)[0]; out[f"s{s}"] = x; z = st(x["2019-04":], 261); print(s, round(z["cagr"], 1), round(z["sr"], 2), f(G), f(Go), flush=True)
pd.DataFrame(out).to_parquet(ME / f"data/luck2_{s0}.parquet")
