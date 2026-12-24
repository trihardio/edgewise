"""The picks as money: buy the day's three at the next open, 1/60 of the account each, sell 20 sessions later (20 baskets, so no start day is chosen). One account of Rp 100m at 1x: real cash, whole lots,
   at most 5% of a stock's daily value, fees 0.15% and 0.25%, one tick a side, price-limit locks. Also: one basket every fifth session, a stop, a trailing exit, 2x costs.
   run(o, h, size, ...) -> daily returns; o = days x 3 stock numbers (-1 = no pick), days counted from 2010."""
from rank import *
A = {q: np.load(D / f"{q}.npy", mmap_mode="r") for q in "OLCR"}; CB = np.load(D / "canbuy.npy", mmap_mode="r"); NX = np.load(D / "nextsell.npy", mmap_mode="r"); V20 = np.load(D / "v20.npy", mmap_mode="r")
CF = pd.DataFrame(np.asarray(A["C"]).T).ffill().to_numpy("float32").T; K = (np.asarray(A["C"]) / np.asarray(A["R"])).astype("float32")                                                 # table price per quoted rupiah
KF = pd.DataFrame(K.T).ffill().to_numpy("float32").T
def tick(p): return 1. if p < 200 else 2. if p < 500 else 5. if p < 2000 else 10. if p < 5000 else 25.
def run(o, h=20, size=1 / 60, cap=1e8, cx=1., start=2013, stop=None, every=1, phase=0, delay=0, trail=None, info=None, skip=False, ext=None):
    a = T0 + int(np.searchsorted(days[T0:].year, start)); cash = cap; pos = []; eq = [cap]; inv = []; fee = 0.
    for t in range(a, T):
        e = eq[-1]; keep = []                                                                                    # orders use last night's equity
        for p in pos:
            j, q, due, st, bt, hi = p
            if t >= due and NX[j, t] == t:
                px = A["O"][j, t] / KF[j, t]; g = q * (px - cx * tick(px)) * (1 - .0025 * cx); cash += g; info is not None and info.append((j, bt, t, g)); continue
            if t - due >= 60 and NX[j, t] >= T: g = q * CF[j, t] / KF[j, t] * .5; cash += g; info is not None and info.append((j, bt, t, g)); continue            # stopped trading for good: half
            keep.append(p)
        pos = keep; d = t - 1 - delay - T0
        if d >= 0 and (t - a) % every == phase:
            for j in o[d]:
                if j < 0 or not CB[j, t] or (skip and any(p[0] == j for p in pos)): continue
                px = A["O"][j, t] / KF[j, t]; c = (px + cx * tick(px)) * (1 + .0015 * cx); q = np.floor(min(size * e, cash, .05 * V20[t - 1, j]) / c / 100) * 100
                if q > 0: cash -= q * c; pos.append([j, q, t + h, (A["O"][j, t] * (1 - stop)) if stop else 0., t, A["O"][j, t]]); fee += q * c
        for p in pos if ext is not None else ():                                                                 # still among the best on its last evening: kept for another h sessions
            if p[2] == t + 1 and p[0] in ext[t - T0]: p[2] += h
        for p in pos:                                                                                            # a close under the stop, or too far under its best close, sells at the next open
            c = CF[p[0], t]; p[5] = max(p[5], c)
            if (stop and c < p[3]) or (trail and c < p[5] * (1 - trail)): p[2] = min(p[2], t + 1)
        v = sum(p[1] * CF[p[0], t] / KF[p[0], t] for p in pos); eq.append(cash + v); inv.append(v / eq[-1])
    r = pd.Series(np.diff(eq) / np.array(eq[:-1]), days[a:T]); r.attrs.update(inv=float(np.mean(inv)), turn=fee / np.mean(eq) / len(r) * 243); return r
def stat(r):
    y = r.groupby(r.index.year).apply(lambda x: (1 + x).prod() - 1); c = (1 + r).cumprod(); n = len(r) / 243; w = r.groupby(r.index.to_period("W")).apply(lambda x: (1 + x).prod() - 1); m = r.groupby(r.index.to_period("M")).apply(lambda x: (1 + x).prod() - 1); b = y.idxmax(); q = r[r.index.year != b]
    return dict(cagr=100 * (c.iloc[-1] ** (1 / n) - 1), sharpe=r.mean() / r.std() * 243 ** .5, dd=100 * (1 - c / c.cummax()).max(), exbest=100 * ((1 + q).prod() ** (243 / len(q)) - 1), day=100 * (r[r != 0] > 0).mean(), week=100 * (w > 0).mean(), month=100 * (m > 0).mean(), worst=100 * r.min(), inv=100 * r.attrs.get("inv", np.nan), turn=r.attrs.get("turn", np.nan), years=" ".join(f"{100 * v:.0f}" for v in y))
def show(n, r): s = stat(r); print(f"{n:40.40} " + " ".join(f"{k} {v:.2f}" if k == "sharpe" else f"{k} {v}" if k == "years" else f"{k} {v:.1f}" for k, v in s.items()), flush=True); return s
