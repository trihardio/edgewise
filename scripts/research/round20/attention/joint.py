"""One joint luck check for all four markets: does "buy the winners people are looking up" beat the same winners picked by another name's attention? For each market the whole procedure (all versions, each January the
five with the best Sharpe so far) is run on the real attention and on N shuffles; daily returns are kept. joint.py idx|kr|coin|us SEED N, then joint.py sum. US: 48 of the 360 versions, coins: 72 of the 288."""
import sys
mode = sys.argv[1]; SEED, ND = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 0)
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).parent; ser = lambda p: p.mean() / p.std()
def chain(M, first): return pd.concat([M.loc[M.index.year == y, ser(M[M.index.year < y]).sort_values(ascending=False).index[:5]].mean(axis=1) for y in range(first, 2027)])


def save(real, draw, first, a, z):
    """real() and draw(p) give days x versions"""
    out = {}
    for i in range(z + 1):
        D = real() if i == 0 else draw(); D.index = pd.DatetimeIndex(D.index).tz_localize(None) if D.index.tz is not None else D.index; k = "real" if i == 0 else f"s{SEED}_{i}"; out[f"roll|{k}"] = chain(D, first); out[f"mean|{k}"] = D.mean(axis=1)[str(first):]
        if i % 5 == 0 or i == z: t = ME / f"out/joint_{mode}_{SEED}.tmp"; pd.DataFrame(out).astype("f4").to_parquet(t); t.rename(t.with_suffix(".parquet")); print(i, {c: round(float(ser(v) * a ** .5), 2) for c, v in list(out.items())[-2:]}, flush=True)


rng = np.random.default_rng(SEED)
if mode in ("idx", "kr"):
    sys.argv = [sys.argv[0], "none"]
    if mode == "kr":
        import kr1 as K; import idx8 as G; raw = K.raw; N = K.N
    else:
        import idx8 as G; N = G.N; raw = {k: G.F[k].where(G.live).to_numpy()[np.maximum(G.pos, 0)] for k in ("a3", "a28", "yoy28")}
    art = np.flatnonzero(np.isfinite(raw["a3"]).any(0))
    def draw(): p = np.arange(N); p[art] = rng.permutation(art); return G.grid(G.pct({k: x[:, p] for k, x in raw.items()}))
    save(lambda: G.grid(G.pct(raw)), draw, 2019, 245, ND)
elif mode == "coin":
    import coin6 as C; R = C.RAW; art = np.flatnonzero(R["a3"].notna().any().to_numpy()); G = [g for g in C.GRID if g[2] == .7 and g[5] == .1]
    def draw(): q = np.arange(len(C.P.cols)); q[art] = rng.permutation(art); return C.grid(C.ranks({k: pd.DataFrame(x.to_numpy()[:, q], x.index, x.columns).where(R["a3"].notna()) for k, x in R.items()}), G)
    save(lambda: C.grid(C.ranks(R), G), draw, 2022, 365, ND)
elif mode == "us":
    import us_book as U; att = {k: np.array(np.load(U.O / f"F_{k}.npy", mmap_mode="r")[:, U.K]) for k in ("a3", "yoy28", "a28")}; n = len(U.K)
    def books(p):
        F = {k: U.rk(x[:, p]) for k, x in att.items()}; F = {"a3": F["a3"], "yoy28": F["yoy28"], "mix": (F["a3"] + F["a28"] + F["yoy28"]) / 3}; X = {}
        for m, x in U.M.items():
            for q in (.05, .1):
                win = x > 1 - q
                for f, y in F.items():
                    z = U.rank(np.where(win, y, np.nan)) > 1 - .33
                    for H in (5, 21): X[f"{m} {q} {f} H{H}"] = U.ret(U.weights(z, H))[0]
        return pd.DataFrame(X)
    save(lambda: books(np.arange(n)), lambda: books(rng.permutation(n)), 2019, 252, ND)
else:
    b = pd.bdate_range("2019-01-01", "2026-11-30"); L = {}; SH = lambda x: ser(x) * 261 ** .5; cg = lambda x: 100 * ((1 + x).prod() ** (261 / len(x)) - 1)
    for m in ("idx", "coin", "us", "kr"):
        fs = sorted((ME / "out").glob(f"joint_{m}_*.parquet")); d = pd.concat([pd.read_parquet(f) if i == 0 else pd.read_parquet(f).drop(columns=["roll|real", "mean|real"]) for i, f in enumerate(fs)], axis=1).astype("f8"); L[m] = (1 + d).cumprod().reindex(b.union(d.index)).ffill().reindex(b).pct_change(fill_method=None)
    rows = []; r = np.random.default_rng(9)
    for s in ("roll", "mean"):
        for m, d in L.items():
            x = d.filter(like=s + "|").dropna(how="all"); a, q = SH(x[f"{s}|real"]), np.array([SH(x[c]) for c in x if not c.endswith("real")]); print(f"{s} {m:4} Sharpe {a:5.2f} against luck {q.mean():5.2f} +- {q.std():.2f} ({len(q)} draws), beats {(q < a).mean():.2f} | cagr {cg(x[f'{s}|real']):5.1f} against {np.mean([cg(x[c]) for c in x if not c.endswith('real')]):5.1f}")
        for cols in (["idx", "coin", "us", "kr"], ["idx", "coin", "us"]):
            def port(names):
                W = pd.DataFrame({m: L[m][names[m]] for m in cols}); v = W.rolling(126, min_periods=60).std().shift(1); t = (1 / v).where(W.notna()); f = t.index.to_series().groupby(t.index.to_period("M")).transform("first"); t = t.div(t.sum(axis=1), axis=0).fillna(0).reindex(f).set_axis(t.index); return (t * W.fillna(0)).sum(axis=1)["2019-04":]
            x = port({m: f"{s}|real" for m in cols}); q = []; [q.append(port({m: r.choice([c for c in L[m] if c.startswith(s) and not c.endswith("real")]) for m in cols})) for _ in range(400)]; qs = np.array([SH(v) for v in q]); print(f"{s} {'+'.join(cols)} by inverse volatility: Sharpe {SH(x):.2f} cagr {cg(x):.1f} dd {100 * (1 - (1 + x).cumprod() / (1 + x).cumprod().cummax()).max():.0f} | luck Sharpe {qs.mean():.2f} +- {qs.std():.2f}, cagr {np.mean([cg(v) for v in q]):.1f}, real beats {(qs < SH(x)).mean():.3f}", flush=True)
