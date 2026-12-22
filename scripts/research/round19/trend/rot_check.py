"""Rolling rotation, rebuilt with drift-aware costs, then stressed: costs, delay, dropped coins, random coins, BTC at equal volatility."""
import sys
import rot
from rot import *
D = pd.read_parquet("data/sw_rot.parquet"); m = pd.read_pickle("data/sw_rot.pkl")
OP = P["open"].to_numpy()
def exact(W, k=1.0, lag=1, ret=RET):
    """Target weights W (days x coins) known at a close, traded at the open `lag` days later; pays for drift too. A coin with no bar leaves at its last close, 2% worse."""
    T, n = W.shape; out = np.zeros(T); held = np.zeros(n); to = np.zeros(T); gr = np.zeros(T)
    for d in range(lag, T):
        gone = np.isnan(OP[d]); tgt = np.where(gone, 0, W[d - lag])
        dw = np.abs(tgt - held); cost = k * float((dw * SIDE).sum() + .02 * held[gone].sum())
        r = tgt * ret[d]; p = r.sum() - cost; out[d] = p; to[d] = dw.sum(); gr[d] = tgt.sum()
        held = tgt * (1 + ret[d]) / max(1 + r.sum(), 1e-6)
    return pd.Series(out, M.idx), to, gr
cfg = [{k: m.loc[i, k].item() if hasattr(m.loc[i, k], "item") else m.loc[i, k] for k in "U K lb gate H inv adj".split()} for i in m.index]
def book(picks):                                                         # yearly picks -> one weight matrix
    W = np.zeros(c.shape, np.float32); yr = M.idx.year
    for y, b in picks.items():
        w = sum(w_rot(**cfg[int(i)]) for i in b) / len(b); on = np.asarray(yr == y); on = np.r_[on[1:], on[-1]]   # weights set at the last close of y-1 trade on 1 Jan
        W[on] = w[on]
    return W
def line(n, x):
    x = x["2020":]; s = stat(x); w = x[x.index.year != 2021]; print(f"{n:34}", {a: round(float(b), 2) for a, b in s.items()}, years(x), "| no 2021:", round(float(stat(w)["cagr"]))); return x
if __name__ == "__main__":
    keep = {}
    for how, k in (("sharpe", 20), ("mar", 20), ("sharpe", 100)):
        x, p = rolling(D, 2020, k=k, how=how); W = book(p); keep[how, k] = W; np.save(f"data/W_{how}{k}.npy", W)
        a, to, g = exact(W); line(f"{how} {k}", a); print("   turnover/day", round(to[-2500:].mean(), 3), "gross", round(g[-2500:].mean(), 2))
        line("  2x costs", exact(W, 2)[0]); line("  5 days late", exact(W, 1, 6)[0]); line("  one day late", exact(W, 1, 2)[0])
        if how == "sharpe" and k == 20:
            for y in p: print("  ", y, pd.DataFrame([cfg[int(i)] for i in p[y]]).astype(str).agg(lambda s: s.value_counts().index[0]).to_dict())
