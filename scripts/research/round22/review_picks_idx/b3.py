"""Blind rebuild, step 3: six scores on one scale, the shipped order, grades, and what the first three of a day earn over 20 sessions."""
import sys, pathlib, glob, numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; D = ME / "data"; V = ME.parents[1] / "round22/idx_dead/data/mirror/new/scripts/research/round20/review_idx_improve/data"
b = np.load(D / "base.npz"); days = pd.DatetimeIndex(b["days"]); pool = b["pool"]; T, N = pool.shape; F = pd.DataFrame
d = pd.read_parquet(D / "rows.parquet", columns=["i", "j"]); i, j = d.i.to_numpy(), d.j.to_numpy()
rk = lambda x: F(np.where(pool & np.isfinite(x), x, np.nan)).rank(axis=1, pct=True).to_numpy("float32")
wide = lambda v: (lambda a: (a.__setitem__((i, j), v), a)[1])(np.full((T, N), np.nan, "float32"))
Cl = b["C"]; Cf = F(Cl).ffill(limit=60); strg = rk(((Cf / Cf.shift(252) - 1) / (Cf / Cf.shift(1) - 1).rolling(250, min_periods=200).std()).to_numpy())
net = np.load(V / "net_s.npy")[:T]; w = np.load(V / "weights_1.npz"); vote = .5 * w["WL"][:T] + .5 * w["WN"][:T]
S = [rk(.75 * rk(net) + .25 * strg), rk(vote)]
L = np.mean([np.load(f) for f in sorted(glob.glob(str(D / "lgb_?.npy")))], 0); S += [rk(wide(L[:, k])) for k in range(4)]; S = np.stack(S)
nm = ["neural", "vote", "place", "extra", "top", "win"]
if __name__ == "__main__":
    top = (np.nan_to_num(S) > .95); cnt = top.sum(0); mean = np.nanmean(S, 0); full = np.isfinite(S).all(0) & pool; order = np.where(full, cnt + mean, np.nan)
    np.savez(D / "scores.npz", S=S.astype("float32"), order=order.astype("float32")); f20 = np.load(D / "f20.npy"); yr = days.year.to_numpy()
    def three(s, f=f20, k=3):
        s = np.where(np.isfinite(s) & np.isfinite(f), s, -np.inf); q = np.argsort(-s, 1, kind="stable")[:, :k]; v = np.take_along_axis(f, q, 1); return np.where(np.isfinite(np.take_along_axis(s, q, 1)), v, np.nan)
    show = lambda n, v: print(f"{n:9} mean {100 * np.nanmean(v[yr >= 2015]):5.2f} win {100 * np.nanmean((v[yr >= 2015] > 0)[np.isfinite(v[yr >= 2015])]):4.1f}", [round(100 * float(np.nanmean(v[yr == y])), 1) for y in range(2015, 2027)])
    show("SHIPPED", three(order)); [show(n, three(S[k])) for k, n in enumerate(nm)]; show("mean6", three(np.where(full, mean, np.nan))); show("mean4", three(np.where(full, S[2:].mean(0), np.nan))); show("pool", np.where(pool, f20, np.nan))
    g = np.where(cnt >= 4, "A", np.where(cnt == 3, "B", np.where(cnt >= 1, "C", np.where(S[3] < .4, "F", "D")))); m = full & np.isfinite(f20) & (yr >= 2015)[:, None]
    for x in "ABCDF": k = m & (g == x); print(x, k.sum(), "mean", round(100 * f20[k].mean(), 2), "win", round(100 * (f20[k] > 0).mean(), 1), "median", round(100 * float(np.median(f20[k])), 2))
