"""The same votes, fewer names: buy a stock when at least a share `hi` of the voters hold it, keep it while at least `lo` do, at most N slots of 1/N, rest in cash. abstop.py tags"""
from absbook import *
def slots(P, V, hi, lo, N, k=1., lag=0, cash=0., start=None):
    w = np.zeros(P.N); out = np.zeros(P.T); ex = np.zeros(P.T); tn = np.zeros(P.T); nt_ = 0; a = P.idx.searchsorted(pd.Timestamp(f"{Y0}-01-01")) - 1
    for t in range(a, P.T - 1 - lag):
        v = V[t]; keep = (w > 0) & (v >= lo); new = np.where(keep, w, 0); fr = N - int(keep.sum())
        if fr > 0:
            c_ = np.nonzero((v >= hi) & P.u[:, t] & ~keep)[0]
            for i in c_[np.argsort(-v[c_])][:fr]: q = min(1 / N, 1 - new.sum()); new[i] = q if q > .2 / N else 0; nt_ += q > .2 / N
        d = new - w; c = k * (np.maximum(d, 0) @ P.buy[:, t] + np.maximum(-d, 0) @ P.sell[:, t]); j = t + 1 + lag; r = P.net[:, j]; g = new @ r + cash * (1 - new.sum()) / 245; out[j] = g - c; ex[j] = new.sum(); tn[j] = np.abs(d).sum(); w = new * (1 + r) / (1 + g - c)
    return pd.Series(out, P.idx), pd.Series(tn, P.idx), pd.Series(ex, P.idx), nt_
if __name__ == "__main__":
    S = f"{Y0}-01-01"; P = Panel("idx", end="2026-12-22", R=10, seed=99); W = sum(np.load(f"{ME}/data/abs_{t}.npy") for t in TAGS) / len(TAGS); V = W * 14; print("votes for the best stock of a day, p10/50/90", np.percentile(V[1800:].max(1), (10, 50, 90)).round(2), "10th best", np.percentile(np.sort(V[1800:], 1)[:, -10], (10, 50, 90)).round(2))
    for N_ in (8, 15):
        for hi, lo in ((.15, .08), (.25, .12), (.35, .17), (.25, .2), (.2, .05)): x, tu, ex, m = slots(P, V, hi, lo, N_); log("abstop", f"{'+'.join(TAGS)} N{N_} in{hi} out{lo} exp{ex[S:].mean():.2f} buys{m}", x, S, 245)
