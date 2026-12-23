"""The lab's own code, one choice moved at a time; every run repeats the full chain (21 books, yearly choice)."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "us_text")); import numpy as np, pandas as pd
import final as F
H = Path(__file__).parent / "data"; W = F.W; T, yr, T0 = F.T, F.yr, F.A0; t = np.arange(T0, T)
e, A0_, F3 = F.pool(); tt = pd.read_parquet(W / "lib_t.parquet")
def types(e, fresh=21, cap=.03, drop=()):
    ok = e.index[e.f2 < cap]; q = tt[(tt.since > fresh) & tt.o.isin(ok) & ~tt.ty.isin(drop)]; return {ty: g.o.values for ty, g in q.groupby("ty") if len(g) >= 100}
def st(r): r = np.asarray(r); c = np.cumprod(1 + r); return f"{100 * (c[-1] ** (252 / len(r)) - 1):5.1f} sh {r.mean() / r.std() * 252 ** .5:4.2f} dd {100 * (1 - c / np.maximum.accumulate(c)).max():4.1f}"
def chain(e, A, nmin=100, shift=0., **kw):
    Z = {}; old = F.rule; F.rule = lambda e, A, Y, a, b, **k: old(e, A, Y, a, b + shift, nmin=nmin)
    try:
        for bar in F.BARS:
            for h in (42, 63, 84): Z[(bar, h)] = F.book(e, A, F3, bar, h, **kw)[1]["ret"]
    finally: F.rule = old
    ch = np.zeros(len(t))
    for Y in range(2015, 2027):
        m = yr[t] == Y; past = yr[t] < Y; ch[m] = np.mean([Z[k][m] for k in Z], 0) if Y < 2017 else Z[max(Z, key=lambda k: Z[k][past].mean() / (Z[k][past].std() + 1e-12))][m]
    s = t >= np.searchsorted(yr, 2015); return ch[s], Z[((2.5, .02), 63)][s], np.mean(list(Z.values()), 0)[s]
res = {}
def go(nm, *a, **k): r = chain(*a, **k); res[nm] = r; print(f"{nm:34s} chain {st(r[0])} | main {st(r[1])} | mean21 {st(r[2])}", flush=True)
if __name__ == "__main__":
    go("as the lab ran it", e, types(e))
    for s in (-.005, -.0025, .0025, .005): go(f"bar moved {100 * s:+.2f}%", e, types(e), shift=s)
    for n in (60, 150): go(f"min cases {n}", e, types(e), nmin=n)
    for f in (10, 42): go(f"fresh {f}", e, types(e, fresh=f))
    for c in (.02, .05): go(f"fee ceiling {c}", e, types(e, cap=c))
    go("without 3.02+1.01 not 2.03", e, types(e, drop=("8-K 3.02+1.01 not 2.03",)))
    q = e.copy(); q["net"] = -q.x63.clip(-1, 3) - q.f2 * .25 - 2 * F.side_cost(q.mc.values) - .001; go("judged against IWM, not matched", q, types(q))
    q = e.copy(); q["net"] = q.net.clip(-1, 1); go("returns clipped at 100%", q, types(q))
    for nm, kw in (("risk 0.0006", dict(risk=.0006)), ("risk 0.0010", dict(risk=.0010)), ("cap 3%", dict(cap=.03)), ("hedge by beta", dict(hedge="beta")), ("one session late", dict(delay=1))): go(nm, e, types(e), **kw)
    np.savez(H / "neigh.npz", **{k: np.array(v) for k, v in res.items()}); c = [r[0] for r in res.values()]; g = [100 * (np.prod(1 + x) ** (252 / len(x)) - 1) for x in c]; print("chain CAGR over", len(g), "runs: median", np.median(g).round(2), "min", np.min(g).round(2), "max", np.max(g).round(2))
