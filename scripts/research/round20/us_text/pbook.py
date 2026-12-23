"""From monthly scores to a daily book: names in the best (or worst) share of the ranking, held until they leave a wider band. Trades at the open after the ranking."""
from book import *
from ml import *
def lists(g, s, share=.1, band=.2, side=1, ok=None, step=21):
    """want[t] for sessions after each ranking date"""
    d = pd.DataFrame(dict(t=g.t.values, j=g.j.values, s=side * s)); d = d[np.isfinite(d.s) & (ok if ok is not None else True)]; d["q"] = d.groupby("t").s.rank(pct=True, ascending=False); held = set(); S = [np.empty(0, int)] * (T + 1)
    for t, x in d.groupby("t"):
        new = set(x.j.values[x.q <= share]); keep = held & set(x.j.values[x.q <= band]); held = new | keep; a = np.fromiter(held, int, len(held))
        for u in range(t + 1, min(t + 1 + step, T + 1)): S[u] = a
    return S
def feemat():
    """yearly borrow per stock and day (monthly steps) from the fee model -> data/fee.npy"""
    f = W / "fee.npy"
    if not f.exists():
        m = pickle.load(open(W / "fee_model.pkl", "rb")); fp = first_print(); X = np.lib.format.open_memmap(W / "fee.tmp.npy", "w+", "f4", (T, N)); 
        for t in range(400, T, 21):
            p = np.array(P[t - 1]); mc = np.array(MC[t - 1]); q = np.flatnonzero((LAST >= t - 1) & (mc > 0)); p = np.where(np.isfinite(p), p, np.array(P[t - 2])); r = np.array(R[t - 60:t])[:, q]; c = np.array(CL[max(0, t - 252):t + 1])[:, q]
            e = pd.DataFrame(dict(mc=mc[q], p=np.nan_to_num(p[q], nan=5.), sd60=r.std(0), m126=c[-1] - c[-127], m21=c[-1] - c[-22], dv20=np.array(DV20[t - 1])[q], hi52=c[-1] - c.max(0), age=np.minimum(t - fp[q], 1500))); v = np.full(N, .6, "f4"); v[q] = charge(e, m); X[t:t + 21] = v
        X[:400] = .1; X.flush(); del X; (W / "fee.tmp.npy").rename(f)
    return np.load(f, mmap_mode="r")
