"""Where does waiting lose? Biggest coin-steps of the rest when every trade waits until 04:00, and the same loss by book."""
from engine import *
Q = np.load(D / "net_perp.npz")["Q"].astype(float); rest = np.zeros(N); X = np.zeros((T, N), np.float32)
for t in range(T):
    rest = np.where(LIVE[t], rest + Q[t], 0)
    if t % 6 == 1: rest[:] = 0
    X[t] = rest * NET[t]; rest = rest * (1 + RET[t])
f = np.argsort(-np.abs(X), axis=None)[:14]; print("total", X.sum() / 4.92 * 100)
for k in f: t, j = np.unravel_index(k, X.shape); print(IX[t], SY[j], "rest x move %.3f%%" % (100 * X[t, j]), "price step %.2f" % RET[t, j], "funding %.4f" % FUND[t, j])
h = np.array([X[i::6].sum() for i in range(6)]) / 4.92 * 100; print("by hour of day, %/yr", h.round(2)); s = np.sort(X.sum(0)); print("coins worst/best", [(SY[j], round(100 * float(X.sum(0)[j]), 2)) for j in np.argsort(-np.abs(X.sum(0)))[:8]]); d = pd.Series(X.reshape(ND, 6, N).sum((1, 2)), DAYS); print((d.sort_values(ascending=False).head(6) * 100).round(2).to_dict(), "without 10 biggest days", round(100 * d.drop(d.abs().nlargest(10).index).sum() / 4.92, 2))
S = pd.read_parquet(D / "share_perp.parquet")
for b in PERP:
    q, _ = trades(b); q = q * np.repeat(S[b].to_numpy(np.float32), 6)[:, None]; a = q[0::6]; g = (a * NET[0::6]).sum() / 4.92 * 100; print(f"{b:13} its 00:00 trades earn in the first 4 hours {g:+.2f}%/yr of the account; in the next 20 h", round(float(sum((a * (NET[i::6])).sum() for i in range(1, 6)) / 4.92 * 100), 2))
