"""Slot book: K equal slots at the start, each compounding on its own; swaps at the close of t+1."""
from load import *
def sim(sig, r, cost, K, lam, start="2003-01-01", mult=1.0, delay=1, can=None, charge=None):
    S = sig.to_numpy(); R = np.nan_to_num(r.to_numpy()); C = cost.to_numpy(); D = (cost if charge is None else charge).to_numpy() * mult; Tn = len(S)
    s0 = sig.index.searchsorted(pd.Timestamp(start))
    hold = [None] * K; val = np.full(K, 1.0 / K); out = np.zeros(Tn); ntr = 0; log = []
    for t in range(s0, Tn):
        v0 = val.sum()
        for k in range(K):                              # earn close t-1 -> close t
            if hold[k] is not None: val[k] *= 1 + R[t, hold[k]]
        q = t - delay                                   # signal day
        if q < 0: continue
        row = S[q]
        ok = np.isfinite(row) & np.isfinite(C[q])
        if can is not None: ok &= can[t]
        order = [j for j in np.argsort(-np.where(ok, row, -9)) if ok[j]]
        held = {h for h in hold if h is not None}
        cand = [j for j in order if j not in held]
        for k in sorted(range(K), key=lambda k: row[hold[k]] if hold[k] is not None and np.isfinite(row[hold[k]]) else -9):
            if not cand: break
            h = hold[k]; j = cand[0]
            if h is None or not np.isfinite(row[h]): gain = 9; ch = 0 if h is None else (C[q, h] if np.isfinite(C[q, h]) else .01)
            else: ch = C[q, h] if np.isfinite(C[q, h]) else .01; gain = row[j] - row[h]
            if gain > lam * (ch + C[q, j]):
                dh = 0 if h is None else (D[q, h] if np.isfinite(D[q, h]) else .01); val[k] *= (1 - dh) * (1 - (D[q, j] if np.isfinite(D[q, j]) else .01)); hold[k] = j; cand.pop(0); ntr += 1; log.append((t, k, j))
        out[t] = val.sum() / v0 - 1
    s = pd.Series(out, sig.index).iloc[s0:]
    s.attrs["swaps"] = ntr; s.attrs["log"] = log
    return s
def stats(s):
    e = (1 + s).cumprod(); y = len(s) / 252
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / y) - 1), 1), sharpe=round(s.mean() / s.std() * 252 ** .5, 2), dd=round(100 * (1 - e / e.cummax()).max(), 1))

if __name__ == "__main__":       # toy check: two funds, one swap, money adds up
    ix = pd.bdate_range("2003-01-01", periods=4); f = lambda v: pd.DataFrame(v, ix, ["a", "b"], dtype=float)
    x = sim(f([[1, 0], [0, 1], [0, 1], [0, 1]]), f([[0, 0], [.5, .5], [.1, .2], [.1, .2]]), f([[.01] * 2] * 4), 1, 1)
    assert np.allclose(x.to_numpy(), [0, -.01, 1.1 * .99 * .99 - 1, .2]), x
