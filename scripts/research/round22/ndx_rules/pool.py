"""Strongest Few with a wider pool: the members plus the first names in the waiting line (this month's list from last month-end's values). Same simulator as veto_new.py."""
from wts import *
from wl import cand, OUT, ADS, LP
import wl
sys.path.insert(0, str(R22 / "ndx_rotation")); import rule
BROKEN = set("TLRY LOGC MQ ASRT INDP SLXN VRNA HTHT ONC".split()); wl.OUT = OUT - {"TLRY", "LOGC", "MQ", "ASRT"}      # counts are off but the stocks were real: leaving them out would flatter
lists = {s: cand(s, 45) for s in me if str(days[s]) >= "2011-12"}; ncol = {str(t): i for i, t in enumerate(nm)}; new = {}
def where_(y, j):
    n = mem.get(j) if j >= 0 else ncol.get(y)
    if n is not None: return n
    if j < 0: return None
    if j not in new: new[j] = K + len(new)
    return new[j]
LI = {s: [(where_(y, j), y) for y, x, j in L] for s, L in lists.items()}; KK = K + len(new); RX = np.zeros((T, KK), "f4"); RX[:, :K] = np.clip(R, -.95, 5); PX = np.zeros((T, KK), bool); PX[:, :K] = np.isfinite(P); names = list(map(str, nm)) + [""] * len(new); q0 = np.array([ps(t) for t in range(T)]); lastd = {}
for j, c in new.items(): r = np.asarray(p.R[:, j], "f8"); RX[:, c] = np.clip(np.nan_to_num(r[q0]), -.95, 5); PX[:, c] = np.isfinite(np.asarray(p.P[:, j], "f4"))[q0]; names[c] = YS[j] or last[j]
print("outside columns", len(new), "big one-day moves", [(names[c], str(days[int(np.argmax(np.abs(RX[:, c])))]), round(float(RX[int(np.argmax(np.abs(RX[:, c]))), c]), 2)) for c in sorted(new.values(), key=lambda c: -np.abs(RX[:, c]).max())[:8]])
def member(k):
    m = np.zeros((T, KK), bool); m[:, :K] = M; ks = sorted(LI)
    for s, e_ in zip(ks, ks[1:] + [T]):
        for c, y in LI[s][:k]:
            if c is not None: m[s:e_, c] |= PX[s:e_, c]
    return m
d = pd.to_datetime(days); CL = pd.DataFrame(np.exp(np.cumsum(np.log1p(RX.astype("f8")), 0)), d).where(PX.cumsum(0) > 0); Q = pd.Series(np.cumprod(1 + np.nan_to_num(qqq)), d); MS = [m.to_numpy("f4") for m in rule.measures(CL, Q)]; del CL; a0 = ix("2012-01-03"); RR = np.nan_to_num(RX.astype("f8"))
def sim(mask, top=3, keep=9):
    ranks = [np.where(np.isfinite(m) & mask, -m, np.inf) for m in MS]; w = np.zeros((3, 5, KK)); W = np.zeros((T, KK), "f4")
    for t in range(a0, T):
        w *= 1 + RR[t]; s = w.sum(2, keepdims=True); w = np.divide(w, s, out=np.zeros_like(w), where=s > 0); day = t % 5
        for i, rk in enumerate(ranks):
            o = np.argsort(rk[t], kind="stable")[:keep]; o = o[np.isfinite(rk[t][o])]; held = [k for k in o if w[i, day, k] > 0][:top]; nw = held + [k for k in o[:2 * top] if k not in held][:top - len(held)]; w[i, day] = 0; w[i, day, nw] = 1 / top
        x = w.mean((0, 1)); x[x < .03] = 0; W[t] = x / max(x.sum(), 1e-9)
    pos = np.vstack([np.zeros((2, KK)), W[:-2]]); r = (pos * RR).sum(1); drift = pos * (1 + RR); drift /= np.maximum(drift.sum(1, keepdims=True), 1e-9); to = np.abs(np.vstack([pos[1:], pos[-1:]]) - drift).sum(1); return r - .0005 * np.r_[0, to[:-1]], W
if __name__ == "__main__":
    b = ix("2014-01-01"); n = (T - b) / 252; q = lambda r: "%.1f%% Sharpe %.2f fall %.0f%%" % (100 * (np.prod(1 + r[b:]) ** (1 / n) - 1), (r[b:] - np.nan_to_num(bil[b:])).mean() / r[b:].std() * 252 ** .5, 100 * (1 - np.cumprod(1 + r[b:]) / np.maximum.accumulate(np.cumprod(1 + r[b:]))).max()); base, W0 = sim(member(0)); print("POOL members only", q(base)); by = lambda r: [np.prod(1 + r[yr == y]) - 1 for y in range(2014, 2027)]; b0 = by(base); keep = {0: base}
    for k in (5, 10, 20, 40):
        x, W = sim(member(k)); keep[k] = x; out = (W * ~np.hstack([M, np.zeros((T, KK - K), bool)]))[b:]; dd = x[b:] - base[b:]; top_ = np.argsort(-out.sum(0))[:8]; print(f"+ first {k} in line", q(x), f"difference t {dd.mean()/dd.std()*len(dd)**.5:.1f}, money outside the index {100*out.sum(1).mean():.0f}% | by year", " ".join(f"{y}:{100*(u-v):+.0f}" for y, u, v in zip(range(2014, 2027), by(x), b0)), "| most held", ",".join(names[c] for c in top_))
    np.savez(D / "pool.npz", **{str(k): v for k, v in keep.items()})
