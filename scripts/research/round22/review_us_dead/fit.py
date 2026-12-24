"""The live book's 12 models (trees and ridge, all facts and accounts only, 10, 21, 42 sessions), refitted each January. Recipe of filing_drift_2/early.py score(), table and facts chosen here.
usage: fit.py <old|new> <full|drop> <10|21|42> [seeds] [first seed] -> data/sc_<mode>_<facts>_<H>.npz (raw model outputs). drop: without the facts that show the price source (volume over value, last day's move)"""
import sys, time, numpy as np, pandas as pd, warnings; from pathlib import Path
warnings.simplefilter("ignore"); H_ = Path(__file__).resolve().parent; RS = H_.parents[1]; sys.dont_write_bytecode = True; sys.path.insert(0, str(RS / "round20/us_fundamentals")); import gbm
W = H_ / "data"; mode, facts, H = sys.argv[1], sys.argv[2], int(sys.argv[3]); seeds = int(sys.argv[4]) if len(sys.argv) > 4 else 3; first = int(sys.argv[5]) if len(sys.argv) > 5 else 1; sfx = "" if first == 1 else f"_s{first}"
days = np.load(RS / "round19/us_factory/data/meta.npz")["days"]; T = len(days); yr = days.astype("datetime64[Y]").astype(int) + 1970
E = pd.read_parquet(W / f"E_{mode}.parquet"); X = np.load(W / f"X_{mode}.npy"); nm = [str(x) for x in np.load(W / "names.npy")]; a = E.a.values; drop = {"m_turn", "m_r1"} if facts == "drop" else set(); Y = yr[np.minimum(a + 1, T - 1)]
y = np.clip(E[f"y{H}"].values, -.9, 2); qn = a // 63; mu, sd = (pd.Series(y).groupby(qn).transform(g).values for g in ("mean", "std")); t = np.clip((y - mu) / sd, -3, 4); out = {}; t0 = time.time(); zz = lambda b_: np.where(b_ > 0, (b_.astype("f4") - 16) / 16, 0).T
for fs in ("all", "acct"):
    k = [q for q, n in enumerate(nm) if n not in drop and (fs == "all" or n[:2] in ("f_", "v_") or n == "m_mc")]; pg, pr = np.full(len(a), np.nan, "f4"), np.full(len(a), np.nan, "f4")
    for yy in range(2014, 2027):
        te = np.flatnonzero(Y == yy); f = np.searchsorted(yr, yy); tr = np.flatnonzero((a + 1 + H < f) & np.isfinite(t)); B, Ed = gbm.bins(X[tr][:, k]); bt = gbm.bins(X[te][:, k], Ed)[0]
        pg[te] = np.mean([gbm.predict(bt, gbm.fit(B, t[tr].astype("f4"), seed=s)) for s in range(first, first + seeds)], 0)
        G = np.zeros((len(k), len(k))); v = np.zeros(len(k))
        for c in range(0, len(tr), 40000): A = zz(B[:, c:c + 40000]); G += A.T @ A; v += A.T @ t[tr[c:c + 40000]]
        G /= len(tr); pr[te] = zz(bt) @ np.linalg.solve(G + .1 * np.eye(len(k)) * np.trace(G) / len(k), v / len(tr)); print(fs, yy, len(tr), round(time.time() - t0), "s", flush=True)
    out[f"{fs}g"], out[f"{fs}r"] = pg, pr
np.savez(W / f"sc_{mode}_{facts}_{H}{sfx}.npz", **out)
