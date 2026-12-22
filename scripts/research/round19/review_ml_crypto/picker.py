"""Winner picker rebuilt from the claim: my own ranks, 17 raw levels, 13 market-state numbers. Run with EXT=1 so December is scored by the 1 October fit."""
import sys, time
from panel import *
sys.path.insert(0, "./scripts/research/round19/ml_crypto/data/pylib")   # the library only
import lightgbm as lgb
t0 = time.time(); nm = list(np.load(D + "names.npy")); X = np.load(D + "X.npy", mmap_mode="r"); rk = RANK.to_numpy(); T = len(days)
r = C.pct_change(fill_method=None); top = (RANK <= 100); mk = r.clip(-.5, .5).where(top.shift(1).fillna(False).astype(bool)).mean(axis=1); b = r["BTCUSDT"]
M = {f"mk{n}": mk.rolling(n).sum() for n in (1, 7, 30, 90)} | {f"btc{n}": b.rolling(n).sum() for n in (1, 7, 30, 90)}
M |= {"btcv": b.rolling(30).std(), "disp": r.where(top).std(axis=1).rolling(7).mean(), "mf": al(rd("fsig")).where(top).mean(axis=1).rolling(7).mean(),
      "above": (C > C.rolling(50).mean()).where(top).mean(axis=1), "btc200": C["BTCUSDT"] / C["BTCUSDT"].rolling(200).mean() - 1}
M = pd.DataFrame(M).to_numpy("float32"); assert M.shape[1] == 13
LV = ["ret1","ret7","ret30","ret90","dhigh90","dlow30","vol30","vol7","fund1","fund7","flow7","age","mqv","qv7_30","max30","beta60","prem7"]; assert len(LV) == 17
o, h = O.to_numpy("float32"), rd("high").to_numpy("float32"); c = C.to_numpy("float32")
y14 = np.full(o.shape, np.nan, "float32"); up = y14.copy(); fc = pd.DataFrame(c).ffill(limit=14).to_numpy()
for t in range(T - 15):
    x = np.where(np.isfinite(o[t + 15]), o[t + 15], fc[t + 14]); y14[t] = x / o[t + 1] - 1     # a coin that dies is closed at its last price
    with np.errstate(all="ignore"): up[t] = np.nanmax(h[t + 1:t + 15], 0) / o[t + 1] - 1
i0 = days.get_loc(pd.Timestamp("2020-03-15", tz="UTC")); d, s = np.where((rk <= 300) & (np.arange(T)[:, None] >= i0)); n = len(d); K = len(nm)
A = np.zeros((n, K + 17 + 13), "float32")
for k in range(K): A[:, k] = pd.DataFrame(np.where(rk <= 300, X[k], np.nan)).rank(axis=1, pct=True).to_numpy("float32")[d, s] - .5
for j, l in enumerate(LV): A[:, K + j] = X[nm.index(l)][d, s]
A[:, K + 17:] = M[d]; ya, ua, ra = y14[d, s], up[d, s], rk[d, s]; print("rows", A.shape, round(time.time() - t0), "s", flush=True)
PAR = dict(learning_rate=.01, num_leaves=8, feature_fraction=.1, min_data_in_leaf=3000, verbosity=-1, num_threads=3, max_bin=63)
S = {}
JOBS = (("big", 0, 100),) if "big" in sys.argv else (("small", 100, 300), ("all", 0, 300))
for sl, lo, hi in JOBS:
    q = (ra > lo) & (ra <= hi); AA, dd, ss, y, u = A[q], d[q], s[q], ya[q], ua[q]; ok = np.isfinite(y) & np.isfinite(u)
    Y = {"up30": y > .3, "up100": u > 1, "mean": np.clip(y, -.6, 1.5), "dn30": y < -.3}
    V = {k: np.full((T, o.shape[1]), np.nan, "float32") for k in Y}; qs = list(pd.date_range("2021-07-01", "2026-10-01", freq="QS", tz="UTC"))
    for i, q0 in enumerate(qs):
        e = days.get_loc(q0); f = days.get_loc(qs[i + 1]) if i + 1 < len(qs) else T + 1; tr = ok & (dd <= e - 16); te = (dd >= e - 1) & (dd < f - 1)
        DS = lgb.Dataset(AA[tr], free_raw_data=False, params=PAR); 
        for k in Y:
            DS.set_label(np.asarray(Y[k][tr], "float32")); p = 0
            for sd in range(3): p = p + lgb.train(PAR | {"objective": "regression" if k == "mean" else "binary", "seed": sd}, DS, 200).predict(AA[te], num_threads=3) / 3
            V[k][dd[te], ss[te]] = p
    V["updn"] = V["up30"] - V.pop("dn30")
    for k in V: S[f"{sl}_{k}"] = V[k]
    print(sl, round(time.time() - t0), "s", flush=True)
np.savez_compressed("data/scores_big.npz" if "big" in sys.argv else "data/scores.npz", **S)
