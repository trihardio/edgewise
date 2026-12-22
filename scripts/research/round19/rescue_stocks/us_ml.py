"""Walk-forward gradient boosting on every US feature at once (Gap Drift, Oversold, momentum... ranked against each other): refit each January on earlier years only, target = 10-day return over the universe. -> data/us_pred.npy"""
from us_feat import *
from sklearn.ensemble import HistGradientBoostingRegressor as G
Z = setup(); F = feats(Z); U = Z["U"]; y = Z["dt"].year.to_numpy(); C = Z["C"]; n = len(C)
r1 = C / lag(C) - 1; mk = np.nan_to_num(np.nanmean(np.where(U, r1, np.nan), 1)); mv = pd.Series(mk).rolling(20).std().to_numpy(); mr = pd.Series(mk).rolling(20).sum().to_numpy(); z = (C - roll(C, 20, "mean")) / roll(C, 20, "std"); br = (np.where(U, z, 0) < -1.5).sum(1) / np.maximum(U.sum(1), 1)
one = np.ones_like(C); F |= {"mvol": (mv[:, None] * one).astype("float32"), "mret": (mr[:, None] * one).astype("float32"), "breadth": (br[:, None] * one).astype("float32"), "z20": z.astype("float32")}
H = 10; f = np.where(U, fwd(Z, H), np.nan); f = np.clip(f, -.5, .5); ab = f - np.nanmean(f, 1, keepdims=True); ab /= np.nanstd(ab, 1, keepdims=True)
names = list(F); P = np.full_like(C, np.nan); step = np.arange(n) % 5 == 0; X = np.stack([F.pop(k) for k in names], -1); rows = []
for Y in range(2012, 2027):
    te = np.where(y == Y)[0]; tr = np.where((y >= 2007) & (np.arange(n) < te[0] - H - 1) & step)[0]; m = U[tr] & np.isfinite(ab[tr]); a = X[tr][m]; b = ab[tr][m]
    if len(b) > 700000: k = np.random.default_rng(Y).choice(len(b), 700000, False); a, b = a[k], b[k]
    g = G(max_iter=150, learning_rate=.04, max_leaf_nodes=12, min_samples_leaf=2000, l2_regularization=50, random_state=0).fit(a, b)
    for t in te: q = U[t]; P[t, q] = g.predict(X[t][q])
    ic = [pd.Series(P[t, U[t]]).corr(pd.Series(ab[t, U[t]]), method="spearman") for t in te[::5] if np.isfinite(ab[t]).any()]
    q = pd.DataFrame(np.where(U[te], P[te], np.nan)).rank(axis=1, pct=True).to_numpy(); q2 = pd.DataFrame(np.where(Z["big"][te], P[te], np.nan)).rank(axis=1, ascending=False).to_numpy(); ex = f[te] - np.nanmean(f[te], 1, keepdims=True)
    print(Y, len(b), f"IC {np.nanmean(ic):.3f}  top5% {100 * np.nanmean(ex[q > .95]):.2f}  bottom5% {100 * np.nanmean(ex[q < .05]):.2f}  big top20 {100 * np.nanmean(ex[q2 <= 20]):.2f}", flush=True)
np.save(D / "us_pred.npy", P)
