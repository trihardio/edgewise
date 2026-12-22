"""Spot rotation: hold the K strongest of the top-U coins while trend is up, else cash. Daily decision on closed bars, next open fill."""
from lab import *
import time
import os
M = Mkt(os.environ.get("KIND", "spot")); P = M.P; c, o = P["close"], P["open"]
RET = ((o.shift(-1) / o - 1).fillna(c / o - 1).fillna(0) - P["fund"].fillna(0)).to_numpy(np.float32)      # last bar of a dead coin: open to close
dead = c.isna() & c.shift(1).notna(); SIDE = M.side.astype(np.float32)
lc = np.log(c); vol = lc.diff().rolling(30, min_periods=20).std()
def pnl(W, k=1.0):
    W = np.vstack([np.zeros((1, W.shape[1]), np.float32), W[:-1]]); W = np.where(np.isnan(P["open"].to_numpy()), 0, W)
    d = np.abs(np.diff(W, axis=0, prepend=np.zeros((1, W.shape[1]), np.float32)))
    return pd.Series((W * RET).sum(1) - k * (d * SIDE).sum(1), M.idx)
def mom(L):
    if isinstance(L, int): return lc - lc.shift(L)
    return sum((lc - lc.shift(n)) / n**.5 for n in L) / len(L)
LBS = {"14": 14, "30": 30, "60": 60, "90": 90, "mix": (14, 30, 60, 90), "fast": (7, 14, 28), "slow": (60, 120, 200)}
MOM = {}
def w_rot(U, K, lb, gate, H, inv, adj):
    if lb not in MOM: MOM[lb] = mom(LBS[lb])
    m = MOM[lb]; u = (M.rank <= U) & (M.age >= 30) & m.notna() & (m > 0)
    if gate != "none": u = u & M.regime(gate)[0].to_numpy()[:, None]
    s = (m / vol if adj else m).where(u); pick = (s.rank(axis=1, ascending=False) <= K)
    w = pick.astype(np.float32)
    if inv == "vt":                                                      # each slot at 60% yearly volatility at most, never above 1/K
        w = w * (.60 / (vol * 365**.5)).clip(upper=1).fillna(0)
    return (w / K).rolling(H, min_periods=1).mean().fillna(0).to_numpy(np.float32)
if __name__ == "__main__":
    G = grid(U=(2, 5, 10, 20, 50, 100, 200), K=(1, 2, 3, 5, 10), lb=tuple(LBS), gate=("none", "btc100", "both", "alt50"), H=(1, 7), inv=("eq", "vt"), adj=(False, True))
    G = [g for g in G if g["K"] <= g["U"] and not (g["U"] == 2 and g["gate"] in ("both", "alt50"))]
    t = time.time(); R, meta = {}, []
    for i, g in enumerate(G):
        x = pnl(w_rot(**g)); s = stat(x); R[str(i)] = x.to_numpy(np.float32); meta.append({**g, **s, "years": years(x)})
        if i % 200 == 0: print(i, len(G), round(time.time() - t), flush=True)
    pd.DataFrame(R, index=M.idx).to_parquet("data/sw_rot.parquet"); pd.DataFrame(meta).to_pickle("data/sw_rot.pkl")
    log("spot rotation", [(str(g), r, r["years"]) for g, r in zip(G, meta)]); print("done")
