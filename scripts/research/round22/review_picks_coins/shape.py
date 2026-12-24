"""The trade shape (10 a side, 7 days, stop 1 in 50, target 1 in 20) was set on a hand-made score over the same years. Here: 27 shapes over the 16 blind scores,
(a) all shapes averaged, (b) the shape picked each January by Sharpe of earlier years only. Also the scores of 2021 (chosen on half a year) to give the first January something to look at."""
import numpy as np, pandas as pd, pick as P
w = P.w; D = P.D; U, um = P.U, P.um; days = P.days
A, N, H0 = (P.co[k].to_numpy() for k in ("a", "n", "h0")); hb = np.memmap(D / "h.bin", "float32", "r").reshape(-1, 6); T = 168
Z = P.scores(np.load(D / "ds.npy"), y0=2021); i0 = P.I0 - 365; i1 = P.I1
QS = {None: None, .90: .9, .95: .95, .98: .98}; COMBO = [(s, g) for s in (None, .95, .98) for g in (None, .90, .95)]
yr = P.yr; LEV = {}
for y in range(2021, 2027):
    m = (yr < y)[:, None] & np.isfinite(w["up"]); m[np.flatnonzero(yr < y)[-9:]] = False
    LEV[y] = {q: (float(np.quantile(w["up"][m], q)), float(np.quantile(w["dn"][m], q))) for q in (.90, .95, .98)}
nd, nc = U.shape
R = {}
need = np.zeros(U.shape, bool)
for b in range(16):
    for i in range(i0, i1 + 1):
        lo, sh = P.picks(Z[b], i, 20); need[i, lo] = True; need[i, sh] = True
X = {}
for c, (s, g) in enumerate(COMBO):
    L = {k: np.zeros((nd, nc, 7), "float32") for k in "LS"}; XV = {k: np.ones((nd, nc), "float32") for k in "LS"}; XD = {k: np.full((nd, nc), 6, "int8") for k in "LS"}; XK = {k: np.full((nd, nc), -1, "int8") for k in "LS"}
    for i in range(i0, i1 + 1):
        ok = U[i] & np.isfinite(um[i]); js = np.flatnonzero(ok); s0 = (i + 1) * 24 + 4 - H0[js]; live = (s0 >= 0) & (s0 < N[js])
        for k in "LS": XK[k][i, js[live]] = 0
        js = np.flatnonzero(need[i])
        if not len(js): continue
        s0 = (i + 1) * 24 + 4 - H0[js]; h = s0[:, None] + np.arange(T + 1); B = hb[A[js][:, None] + np.clip(h, 0, N[js][:, None] - 1)].astype("float64"); late = h > N[js][:, None] - 1
        cl = B[:, :, 3].copy()
        for k in range(4): B[:, :, k] = np.where(late, cl, B[:, :, k])
        P0 = B[:, 0, 0]; o, hi, lo = (B[:, :T, k] / P0[:, None] for k in (0, 1, 2)); f = np.where(late, 0, B[:, :, 5]) * B[:, :, 0] / P0[:, None]; f[:, 0] = 0; cf = np.cumsum(f, 1); end = B[:, T, 0] / P0; u = um[i, js]; r_ = np.arange(len(js)); lv = LEV[days[min(i + 1, nd - 1)].year]
        for k, sg in (("L", 1), ("S", -1)):
            st = np.full(len(js), 0. if sg > 0 else np.inf) if s is None else np.exp(-lv[s][1] * u) if sg > 0 else np.exp(lv[s][0] * u)
            tg = np.full(len(js), np.inf if sg > 0 else 0.) if g is None else np.exp(lv[g][0] * u) if sg > 0 else np.exp(-lv[g][1] * u)
            hs = lo <= st[:, None] if sg > 0 else hi >= st[:, None]; ht = hi >= tg[:, None] if sg > 0 else lo <= tg[:, None]
            a = np.where(hs.any(1), hs.argmax(1), T); b = np.where(ht.any(1), ht.argmax(1), T); t = np.minimum(a, b); kind = np.where(t == T, 0, np.where(a <= b, 1, 2)); oo = o[r_, np.minimum(t, T - 1)]
            w1 = np.minimum(st, oo) if sg > 0 else np.maximum(st, oo); w2 = np.where(t == 0, tg, np.maximum(tg, oo) if sg > 0 else np.minimum(tg, oo)); px = np.where(kind == 0, end, np.where(kind == 1, w1, w2)); cum = np.zeros((len(js), 8))
            for d in range(1, 8):
                hh = d * 24; mk = o[:, hh] if d < 7 else end; dead = t < hh; cum[:, d] = sg * (np.where(dead, px, mk) - 1 - np.where(dead, cf[r_, np.minimum(t, T)], cf[:, hh]))
            L[k][i, js] = np.diff(cum, axis=1); XV[k][i, js] = px; XD[k][i, js] = np.minimum(t // 24, 6); XK[k][i, js] = kind
    for k in "LS": P.w[k], P.w[k + "X"], P.w[k + "D"], P.w[k + "K"] = L[k], XV[k], XD[k], XK[k]
    for n in (5, 10, 20):
        r = pd.DataFrame({b: P.run(Z[b], i0=i0, i1=i1, n=n, net=True) for b in range(16)}).mean(axis=1); X[f"stop {s} target {g} n {n}"] = r; print(f"stop {s} target {g} n {n}:", {k: v for k, v in P.st(r[r.index.year >= 2022]).items() if k in ("cagr", "sharpe", "dd")}, flush=True)
X = pd.DataFrame(X); X.to_parquet(D / "shapes.parquet"); late = X[X.index.year >= 2022]
print("all 27 shapes averaged", P.st(late.mean(axis=1))); ch, parts = {}, []
for y in range(2022, 2027):
    q = X[X.index.year < y]; best = (q.mean() / q.std()).idxmax(); ch[y] = best; parts.append(X.loc[X.index.year == y, best])
r = pd.concat(parts); r.rename("ret").rename_axis("date").to_csv(D / "shape_rolling.csv"); print("shape picked on earlier years only", ch, P.st(r))
