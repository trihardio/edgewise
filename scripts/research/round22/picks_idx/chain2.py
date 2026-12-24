"""Rolling proof on the second grid: 2015 to 2026 (the learned scores start in 2012), three picks a day from the versions chosen each January, against the app's first three."""
from collections import Counter
from grid2 import *
import chain; chain.Y0 = 2015; Y0 = 2015
def picks(P):
    o = np.full((T - T0, 3), -1)
    for Y, vs in P.items():
        k = np.flatnonzero(YR == Y); W = np.zeros((len(k), N), "float32"); out = np.zeros(len(k))
        for v in vs:
            t = top(SC[V2[v][0]][k], mask2(V2[v])[k]); out += t[:, 0] < 0
            for c in range(3): r = np.flatnonzero(t[:, c] >= 0); W[r, t[r, c]] += 1
        x = W + .5 * nz(M["n"][k]); o[k] = np.where((out > len(vs) / 2)[:, None], -1, top(np.where(W > 0, x, np.nan), W > 0))
    return o
def full(name, o, ref, a, h, f=None):
    f = M[f"f{h}"] if f is None else f; r = res(o, f); d = report(name, r, ref, h); k = YR >= Y0; q = np.take_along_axis(f, np.maximum(o, 0), 1)[k]; q = q[(o[k] >= 0) & np.isfinite(q)]; d.update(pick_up=100 * (q > 0).mean(), win=100 * q[q > 0].mean(), loss=100 * q[q <= 0].mean()); return d
if __name__ == "__main__":
    out = np.load(D / "grid2.npy"); rows = []; L = M["liq"]; old = top(-M["pos"], M["listed"]); ol = top(-M["pos"], M["listed"] & L); P = {K: pick_versions(out, K) for K in (1, 20, 100)}; PM = pick_versions(out, 50, how="m")
    print({Y: V2[p[0]] for Y, p in P[1].items()}); print("20 chosen, scores", Counter(V2[v][0] for p in P[20].values() for v in p).most_common(8), "gates", Counter(V2[v][4] for p in P[20].values() for v in p).most_common(6), "veto", Counter(V2[v][2] for p in P[20].values() for v in p))
    O = {f"chosen, {K}": picks(P[K]) for K in P} | {"chosen by mean, 50": picks(PM)} | {q: top(SC[q], L) for q in ("n", "v", "n+v", "n+v+ret", "n+v+4ml", "4lite", "4ml")} | {"app's first three liquid": ol}; np.savez(D / "top2.npz", **O)
    for a, h in enumerate(HS):
        rf = res(ol, M[f"f{h}"]); rows += [full("app's first three, thin stocks too", old, rf, a, h, M[f"o{h}"])] + [full(n, o, rf, a, h) for n, o in O.items()] + [full("chosen, 100 at 2x costs", O["chosen, 100"], res(ol, M[f"f{h}_2x"]), a, h, M[f"f{h}_2x"])]
    r = pd.DataFrame(rows); r.to_csv(D / "chain2.csv", index=False)
    for h in HS: print(r[r.h == h][["name", "days", "pick_up", "win", "loss", "mean", "med", "t", "vs_old", "t_old", "exbest", "years"]].round(1).to_string(index=False))
