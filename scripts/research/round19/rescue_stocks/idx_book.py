"""One IDX account fed by the pooled signals of all rules. book(...) -> daily return Series; grid; rolling yearly choice."""
import itertools
from idx_lib import *
class Book:
    def __init__(s):
        s.Z = Z = load(); q = np.load(HERE / f"data/idx_tr{OFF}.npz"); s.q = {k: q[k] for k in q.files}; s.day = pd.DatetimeIndex(Z["day"]); s.Cf = Z["Cf"].astype(float); s.ev = s.q["ev"]; s.fam = list(s.q["fam"]); x = pd.Series(Z["X"], s.day)
        s.ihsg = x; s.bull = (x > x.rolling(200).mean()).to_numpy(); c = pd.DataFrame(Z["Cf"]); s.br = (np.where(Z["base"], Z["Cf"] > c.rolling(50).mean().to_numpy(), False).sum(1) / np.maximum(Z["base"].sum(1), 1))
        s.gate = {"none": np.ones(len(x), bool), "bull": s.bull, "breadth": s.br > .5}
    def run(s, mask, exit, N, rank, gate="none", k=1.0, seed=0, cap=1e8, minval=1e9, start="2003-01-01", trades=False, g=1.0, tv=0.):
        q, Z = s.q, s.Z; X = q["X_" + exit]; ev = s.ev; ok = mask & np.isfinite(X[:, 0]) & (Z["val20"][ev[:, 0], ev[:, 1]] >= minval) & s.gate[gate][ev[:, 0]]
        rs = np.nan_to_num(rank, nan=-9) if isinstance(rank, np.ndarray) else np.random.default_rng(seed).random(len(ev)) if rank == "rand" else np.nan_to_num(q["R_" + rank], nan=-9); i = np.where(ok)[0]; i = i[np.lexsort((-rs[i], X[i, 0]))]; a = s.day.searchsorted(pd.Timestamp(start)); n = len(s.day)
        by = {}
        for m in i: by.setdefault(int(X[m, 0]), []).append(m)
        cash, pos, eq, out = cap, {}, np.full(n, np.nan), []; e0 = cap; ex = np.zeros(n); tk, O, R = Z["tick"], Z["O"], Z["R"]
        for t in range(a, n):
            for j in [j for j, p in pos.items() if p[1] < t or (p[1] == t and p[4])]:   # exits at today's open
                p = pos.pop(j); cash += p[0]; out.append(p[3])
            for m in by.get(t, ()):
                j = int(ev[m, 1])
                if len(pos) >= N or j in pos: continue
                raw = O[t, j]; cost = raw * (1 + k * tk[t, j]) * (1 + k * BUY); lot = 100 * float(R[t, j]) * (1 + BUY); w = g / N * (min(1.5, tv / -q["R_lowvol"][m]) if tv else 1); amt = np.floor(min(w * e0, cash) / lot) * lot
                if amt <= 0: continue
                x = int(X[m, 1]); net = X[m, 2] if k == 1 else (1 + X[m, 2]) * raw * (1 + tk[t, j]) * (1 + BUY) / cost * (1 - k * tk[x, j]) * (1 - k * SELL) / ((1 - tk[x, j]) * (1 - SELL)) - 1
                cash -= amt; pos[j] = (amt * (1 + net), x, amt / cost, m, False)
            v = cash
            for j, p in list(pos.items()):
                if p[1] == t: cash += p[0]; v += p[0]; out.append(p[3]); del pos[j]
                else: v += p[2] * s.Cf[t, j]
            eq[t] = e0 = v; ex[t] = 1 - cash / v
        s.expo = pd.Series(ex, s.day)[a:]; r = pd.Series(eq, s.day)[a:].pct_change().fillna(0); return (r, out) if trades else r
def st(r):
    r = r[r.index >= r.index[0]]; e = (1 + r).cumprod(); y = len(r) / 245; return dict(cagr=100 * (e.iloc[-1] ** (1 / y) - 1), sh=r.mean() / (r.std() + 1e-12) * 245 ** .5, dd=100 * (1 - e / e.cummax()).max())
yr = lambda r: " ".join(f"{str(y)[2:]}:{100 * ((1 + g).prod() - 1):.0f}" for y, g in r.groupby(r.index.year))
