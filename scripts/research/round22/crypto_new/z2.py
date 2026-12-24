"""Gate Crowd Book without any choice (average of all 270 versions): does sizing by calmness, a cap a coin, or a zero beta make it better or less dependent on ten coins?"""
from z1_final import *
f = D / "W_270.npy"; keys = list(R.columns)
if f.exists(): W = np.load(f).astype(float)
else:
    W = sum(W_(k) for k in keys) / len(keys); np.save(f, W.astype("float32"))
def neutral(W, gross=None):
    """Same gross on both sides, total as before."""
    g0 = np.abs(W).sum(1, keepdims=True) if gross is None else gross; out = np.zeros_like(W)
    for s in (1, -1): m = np.where(W * s > 0, W, 0); t = np.abs(m).sum(1, keepdims=True); out += np.divide(m, t, out=np.zeros_like(m), where=t > 1e-9) * g0 / 2
    return out
vol = pd.DataFrame(np.log(P.c)).diff().rolling(30, min_periods=20).std().shift(1).to_numpy(); vm = np.nanmedian(np.where(U, vol, np.nan), axis=1, keepdims=True); iv = np.nan_to_num(np.clip(vm / vol, .25, 2.), nan=1.); t0 = P.idx >= "2024-01-01"
b = P.net[:, P.cols.index("BTCUSDT")]; mk = np.where(U, P.net, 0).sum(1) / np.maximum(U.sum(1), 1); x = pd.DataFrame(P.net); beta = (x.rolling(90, min_periods=45).cov(pd.Series(mk)).div(pd.Series(mk).rolling(90, min_periods=45).var(), axis=0)).shift(1).fillna(1).clip(0, 3).to_numpy()
def rec(nm, V, k=1.0):
    y, tn, gr = one(V, nm, k); pc = (V * P.net)[t0].sum(0); o = np.argsort(-pc)[:10]; Z = V.copy(); Z[:, o] = 0; q = st(one(Z, "", k, show=False)[0]); print(f"      gross {gr:.2f} turnover {tn:.3f} worst week {100 * ((1 + y).resample('W').prod() - 1).min():.1f}% ten best coins make {100 * pc[o].sum() / pc.sum():.0f}% | without them {q['cagr']:.1f}% Sh {q['sh']:.2f}"); return y
if __name__ == "__main__":
    y0 = rec("all 270, as they are", W); rec("  2x costs", W, 2.0); V1 = neutral(W * iv); y1 = rec("sized by calmness", V1); rec("  2x costs", V1, 2.0)
    for c in (.02, .01): V = neutral(np.clip(neutral(W, 1.), -c, c)); rec(f"cap {c:.0%} a coin", V)
    V = neutral(np.clip(neutral(W * iv, 1.), -.02, .02)); rec("calmness + cap 2%", V)
    e = (V1 * beta).sum(1, keepdims=True); L_ = np.where(V1 > 0, V1, 0); S_ = np.where(V1 < 0, V1, 0); bl, bs = (L_ * beta).sum(1, keepdims=True), -(S_ * beta).sum(1, keepdims=True); g = np.abs(V1).sum(1, keepdims=True); kl = 2 * bs / np.maximum(bl + bs, 1e-9); ks = 2 * bl / np.maximum(bl + bs, 1e-9); V3 = L_ * kl + S_ * ks; rec("calmness, market beta zero", V3)
    d = y1 - y0 * (y1.std() / y0.std()); print("calmness against plain at equal risk: +", round(100 * d.mean() * 365, 1), "points a year, t", round(d.mean() / d.std() * len(d) ** .5, 2)); y0.rename("ret").rename_axis("date").to_csv(D / "tmp_270.csv"); y1.rename("ret").rename_axis("date").to_csv(D / "tmp_270_calm.csv")
