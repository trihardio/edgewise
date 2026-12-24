"""Does a model input show the price source (SEC prints = died before 2024) or survival? For each fact: how well it alone tells SEC-priced from Yahoo-priced reports of the same year, and what a model of all facts can do. Filing Drift and Insider Scorecard, lab's table and new one."""
import sys, numpy as np, pandas as pd, warnings; from pathlib import Path; warnings.simplefilter("ignore"); sys.dont_write_bytecode = True
H_ = Path(__file__).resolve().parent; RS = H_.parents[1]; W = H_ / "data"; sys.path.insert(0, str(RS / "round20/us_fundamentals")); import gbm
days = np.load(RS / "round19/us_factory/data/meta.npz")["days"]; yr = days.astype("datetime64[Y]").astype(int) + 1970
def auc(s, y): r = pd.Series(s).rank().values; n = y.sum(); return (r[y].sum() - n * (n + 1) / 2) / (n * (len(y) - n))
def one(X, y): o = [];  [o.append(max(abs(auc(np.nan_to_num(X[:, k], nan=-1e9), y) - .5), abs(auc(np.isfinite(X[:, k]) * 1., y) - .5)) + .5) for k in range(X.shape[1])]; return np.array(o)
def model(X, y, tr, te): B, E = gbm.bins(X[tr]); b = gbm.bins(X[te], E)[0]; return auc(gbm.predict(b, gbm.fit(B, (y[tr] - y[tr].mean()).astype("f4"), seed=1)), y[te])
for mode in ("old", "new"):
    E = pd.read_parquet(W / f"E_{mode}.parquet", columns=["a0", "src", "end", "snap", "mc", "j"]); X = np.load(W / f"X_{mode}.npy"); nm = np.load(W / "names.npy").astype(str); y = yr[E.a0]; m = (y >= 2014) & (y <= 2022) & (E.mc < 2e9).values
    for tag, t in (("SEC-priced", (E.src == 0).values), ("SEC prints only", ((E.src == 0) & (E.snap <= 0)).values)):
        o = one(X[m], t[m]); k = np.argsort(-o)[:7]; odd = E.j.values % 2 == 1; tr, te = np.flatnonzero(m & odd), np.flatnonzero(m & ~odd); dr = [q for q, n in enumerate(nm) if n not in ("m_turn", "m_r1")]
        print(f"Filing Drift {mode}, {tag} ({t[m].mean():.2f} of rows): best single facts", ", ".join(f"{nm[q]} {o[q]:.2f}" for q in k), "| model of all facts on other companies: AUC %.2f, without m_turn and m_r1 %.2f, accounts only %.2f" % (model(X, t, tr, te), model(X[:, dr], t, tr, te), model(X[:, [q for q, n in enumerate(nm) if n[:2] in ("f_", "v_")]], t, tr, te)), flush=True)
    del X
    f = pd.read_parquet(W / f"ins_{mode}.parquet", columns=["y", "src", "end", "j", "snap"]); F = np.load(W / f"insF_{mode}.npy"); fn = np.load(W / "insF_names.npy").astype(str); m = f.y.between(2013, 2022).values; t = (f.src == 0).values; o = one(F[m], t[m]); k = np.argsort(-o)[:6]; odd = f.j.values % 2 == 1; ns = [q for q, n in enumerate(fn) if n != "sd"]
    print(f"Insider {mode}, SEC-priced ({t[m].mean():.2f}): best single facts", ", ".join(f"{fn[q]} {o[q]:.2f}" for q in k), "| model AUC %.2f, without sd %.2f" % (model(F, t, np.flatnonzero(m & odd), np.flatnonzero(m & ~odd)), model(F[:, ns], t, np.flatnonzero(m & odd), np.flatnonzero(m & ~odd))), flush=True)
