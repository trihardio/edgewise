"""Rolling proof. Each January score every version on 2006 to last December only, trade the winner (or the average of the best K) for the year,
chain the years. Changing version costs 0.7% of the money invested on each side. Parked cash is laid over the book's idle share."""
from cache import *

PK = ("none", "rp", "gold", "usd", "gold_200", "third")
def parks(idx):
    z = {k: park(idx, k) for k in ("none", "rp", "gold", "usd", "gold_200")}; no = np.zeros(len(idx), bool); z["third"] = ((z["rp"][0] + z["gold"][0] + z["usd"][0]) / 3, no); return z


def over(R, I, pk, sw, pcost=.003):
    """Daily returns with the idle share parked: R, I are (days, versions)."""
    if not pk.any(): return R                       # cash left as cash pays no toll
    il = np.vstack([np.ones((1, R.shape[1])), 1 - I[:-1]]); return R + il * pk[:, None] - pcost * (np.abs(np.diff(il, axis=0, prepend=il[:1])) + il * 2 * sw[:, None])


def score(X, how):
    n = len(X); g = np.log1p(np.clip(X, -.9, None)).sum(0) * 243 / n
    if how == "cagr": return g
    if how == "sharpe": return X.mean(0) / (X.std(0) + 1e-9) * 243 ** .5
    q = np.cumsum(np.log1p(np.clip(X, -.9, None)), 0); dd = (np.maximum.accumulate(q, 0) - q).max(0)
    return np.where(g > 0, g / (dd + .05), g)


def chain(X, I, idx, how="calmar", K=1, first=2011, ok=None, sw=.007):
    """X total returns, I invested share (same columns). Returns the chained daily returns and the choices."""
    yr = idx.year.to_numpy(); out = pd.Series(0., idx[yr >= first]); pick = {}; prev = None
    for y in range(first, yr[-1] + 1):
        tr, te = yr < y, yr == y; s = score(X[tr], how); s = np.where(np.isfinite(s), s, -99); c = np.argsort(-s, kind="stable")[:K]; r = X[te][:, c].mean(1).copy(); i0 = np.where(te)[0][0] - 1
        if prev is not None and set(prev) != set(c): r[0] -= sw * (I[i0, prev].mean() + I[i0, c].mean()) * len(set(c) - set(prev)) / K
        out[idx[te]] = r; pick[y] = list(c); prev = c
    return out, pick


def show(n, r): c, s, d = met(r); print(f"{n:34s} {c:6.1f}% Sh {s:4.2f} DD {d:6.1f} |", " ".join(f"{v:+d}" for v in years(r).values()), flush=True)


if __name__ == "__main__":
    f = sys.argv[1]; R = pd.read_parquet(ME / f"data/{f}_ret.parquet"); I = pd.read_parquet(ME / f"data/{f}_inv.parquet"); idx = R.index; Z = parks(idx); n = np.array(R.columns)
    print(len(n), "versions; years 2011..2026")
    base = "v10|r0|base|1%|p0"; bi = list(n).index(base)
    for p in PK: show(f"v10 as it is + {p}", pd.Series(over(R.to_numpy()[:, [bi]], I.to_numpy()[:, [bi]], *Z[p])[:, 0], idx)["2011":])
    X0 = R.to_numpy(float); I0 = I.to_numpy(float)
    for p in ("none", "rp", "gold", "third"):
        X = over(X0, I0, *Z[p])
        for how in ("calmar", "sharpe", "cagr"):
            for K in (1, 10):
                r, pick = chain(X, I0, idx, how, K); show(f"chain {p} {how} top{K}", r)
                if K == 1: print("     ", {y: n[c[0]] for y, c in pick.items() if y in (2011, 2015, 2019, 2022, 2026)})
