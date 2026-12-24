"""After reading the lab's code: same scores or same results swapped one at a time, to explain the gap in the picks. Also the lab's own learned scores and forms in my simulator."""
import sys; from sim import *; import b3; LD = ME.parent / "picks_idx/data"
days, pool, T, N, F = b3.days, b3.pool, b3.T, b3.N, b3.F; yr = np.asarray(days.year); nm = np.load(D / "base.npz")["names"].astype(str)
ld = pd.DatetimeIndex(np.load(LD / "days.npy")); ln = np.load(LD / "names.npy").astype(str); ri, ci = days.get_indexer(ld), pd.Index(nm).get_indexer(ln)
def lab(a):  # lab array stocks x days or days x stocks from its own first day, to my grid
    a = a.T if a.shape[0] == len(ln) else a; o = np.full((T, N), np.nan, "float32"); r = np.flatnonzero(ri >= 0); c = np.flatnonzero(ci >= 0); o[np.ix_(ri[r], ci[c])] = a[np.ix_(r + (len(a) - len(ld)) * 0, c)]; return o
liq = lab(np.load(LD / "liq.npy").astype("float32")) > 0; f_lab = lab(np.load(LD / "f20.npy")); f_lab[f_lab > 5] = np.nan; f_me = np.load(D / "f20.npy")
m = pd.read_parquet(LD / "ml2_lean.parquet"); X = {}
for q in ("ret", "top", "rank", "up"): a = np.full((len(ld), len(ln)), np.nan, "float32"); a[m.i, m.j] = m[q]; X[q] = lab(a)
pr = lambda x: F(x).rank(axis=1, pct=True).to_numpy("float32"); nz = np.nan_to_num
V = b3.V; net = np.load(V / "net_s.npy")[:T]; W = np.load(V / "final_W.npz")["W"]
nets = sum(np.load(V / f"net_{s}.npy")[:T] for s in "pqrsu") / 5
n = pr(np.where(liq, nets, np.nan)); v = nz(pr(np.where(W > 0, W, np.nan))); SCL = [n, v] + [pr(np.where(liq, X[q], np.nan)) for q in ("ret", "top", "rank", "up")]
def six(ks, cut):
    s = [SCL[k] for k in ks]; ok = liq & np.isfinite(SCL[2]); return np.where(ok, (sum((nz(x) >= cut).astype("int8") for x in s) if cut else 0) + sum(nz(x) for x in s) / len(s), np.nan)
if __name__ == "__main__":
    np.savez(D / "labscores.npz", S=np.stack(SCL), liq=liq)
    mine = np.load(D / "scores.npz")["order"]; labo = six(range(6), .95)
    def three(s, f, y0=2013):
        s = np.where(np.isfinite(s) & np.isfinite(f), s, -np.inf); q = np.argsort(-s, 1, kind="stable")[:, :3]; o = np.isfinite(np.take_along_axis(s, q, 1)); v = np.where(o, np.take_along_axis(f, q, 1), np.nan)[yr >= y0]; a = np.isfinite(v); return f"mean {100 * v[a].mean():.2f} up {100 * (v[a] > 0).mean():.1f}% med {100 * np.median(v[a]):.2f}"
    for t, s in (("lab scores", labo), ("my scores", mine)):
        for u, f in (("lab results", f_lab), ("my results", f_me)): print(t, "|", u, "| 2013 on:", three(s, f), "| 2015 on:", three(s, f, 2015))
    k = np.isfinite(f_lab) & np.isfinite(f_me) & pool & liq & (yr >= 2013)[:, None]; print("results, corr", np.corrcoef(f_lab[k], f_me[k])[0, 1].round(4), "lab mean", f_lab[k].mean().round(4), "mine", f_me[k].mean().round(4), "median difference", np.median(f_lab[k] - f_me[k]).round(5), "n", k.sum(), "liq only lab", (liq & ~pool & (yr >= 2013)[:, None]).sum(), "only mine", (pool & ~liq & (yr >= 2013)[:, None]).sum())
