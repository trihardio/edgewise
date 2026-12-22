"""Own book simulator. Decide at the close, trade at the next open. Constant account for lots and the 5% volume cap, returns on equity."""
import pathlib
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent
_z = np.load(ME / "data/panel.npz"); days = pd.DatetimeIndex(_z["days"]); T = np.searchsorted(days, pd.Timestamp("2026-12-22")); days = days[:T]; names = _z["names"]
C, O, H, L, R, val, vw = (_z[k][:T].astype(np.float64) for k in ("C", "O", "H", "L", "R", "val", "vw")); trd = np.isfinite(C)
Cf = pd.DataFrame(C).ffill().to_numpy(); Rf = pd.DataFrame(R).ffill().to_numpy(); v20 = pd.DataFrame(val).rolling(20).mean().to_numpy()
prevC = np.vstack([Cf[:1], Cf[:-1]])
def tick(p): return np.select([p < 200, p < 500, p < 2000, p < 5000], [1., 2., 5., 10.], 25.)
def cap_up(p): return np.select([p <= 200, p <= 5000], [.35, .25], .20)
def sim(score, gate, n=10, keep=40, every=5, off=0, start="2011-01-01", stop="2026-12-22", cost=1.0, acct=1e8, use_gate=True, fill="open", late=0, ban=(), dead=0, log=None, trail=False, bearout=False, plan=None):
    """score: T x N, higher is better, nan = not tradable. gate: T, share above the 50-day average."""
    a, b = np.searchsorted(days, [pd.Timestamp(start), pd.Timestamp(stop)]); cash = 1.0; pos = {}; eq = np.ones(b - a); inv = np.zeros(b - a); sellq = set(); buyq = []; turn = 0.; prev = 1.0
    yr = days.year.to_numpy(); ex = trail_exit(); cur = None; X = pd.Series(_z["X"][:T].astype(float)); m2, m5 = X.rolling(200).mean(), X.rolling(50).mean(); bull = ~((X < m2) & (m5 < m2)).to_numpy()
    for t in range(a, b):
        flip = False
        if plan is not None and t + 1 < T and yr[t + 1] != cur:                                       # shape for next session's year; a new shape sells everything first
            new = plan[yr[t + 1]]; flip = cur is not None and new != plan[cur]; cur = yr[t + 1]; n, keep, every, trail, use_gate, bearout = new
        px = O if fill == "open" else (C if fill == "close" else np.where(np.isfinite(vw), vw, O))
        for s in list(sellq):
            if s not in pos: sellq.discard(s); continue
            if not trd[t, s]: continue
            if H[t, s] == L[t, s] and C[t, s] < prevC[t, s] * .94: continue                         # locked at the lower limit
            q = px[t, s] / Cf[t, s] * R[t, s]; k = max(1 - cost * (.0025 + tick(q) / q), .3)
            got = pos[s][0] * px[t, s] * k; cash += got; turn += got / prev
            if log is not None: log.append((days[pos[s][2]], days[t], names[s], got / pos[s][1] - 1, pos[s][1]))
            del pos[s]; sellq.discard(s)
        left = n - len(pos)
        for s in buyq:
            if left <= 0: break
            if s in pos or not trd[t, s]: continue
            q = px[t, s] / Cf[t, s] * R[t, s]; pq = prevC[t, s] / Cf[t, s] * R[t, s]
            if q >= pq * (1 + cap_up(pq)) - 1.01 * tick(pq): continue                                 # opens locked at the upper limit
            w = min(prev / n, cash, .05 * v20[t - 1, s] / acct * prev); lots = np.floor(w / prev * acct / (q * 100)) if q > 0 else 0
            w = lots * q * 100 / acct * prev
            if w <= 0: continue
            pos[s] = [w * (1 - cost * (.0015 + tick(q) / q)) / px[t, s], w, t]; cash -= w; turn += w / prev; left -= 1
        buyq = []
        if dead:
            for s in [s for s in pos if t - last(t, s) >= 60]: cash += (1 - dead) * pos[s][0] * Cf[t, s]; del pos[s]
        hold = sum(p[0] * Cf[t, s] for s, p in pos.items()); prev = cash + hold; eq[t - a] = prev; inv[t - a] = hold / prev
        if flip:
            x = score[t]; ok = np.flatnonzero(np.isfinite(x)); o = ok[np.argsort(-x[ok], kind="stable")]; sellq = set(pos)
            if (not use_gate or gate[t] > .4) and (not bearout or bull[t]): buyq = [s for s in o if s not in pos][:n + 5]
            continue
        if trail or (t - off) % every == 0 or late:
            if late: 
                if (t - off - late) % every: continue
            u = t - late; x = score[u]; ok = np.flatnonzero(np.isfinite(x)); o = ok[np.argsort(-x[ok], kind="stable")]; o = [s for s in o if s not in ban]; top = set(o[:keep])
            if trail: sellq |= {s for s in pos if ex[u, s]}; o = [s for s in o[:max(1, len(ok) // 10)] if not ex[u, s]]
            else: sellq |= {s for s in pos if s not in top}
            if bearout and not bull[u]: sellq |= set(pos); continue
            if not use_gate or gate[u] > .4: buyq = [s for s in o if s not in pos][: n + 5]
    HELD[:] = [(names[s], str(days[v[2]].date())) for s, v in pos.items()]
    r = pd.Series(eq, index=days[a:b]).pct_change(); r.iloc[0] = eq[0] - 1; r.attrs.update(inv=inv.mean(), turn=turn / ((b - a) / 242)); return r
HELD = []   # what the last run still held
_e = None
def trail_exit():
    global _e
    if _e is None:
        c = pd.DataFrame(Cf); h = pd.DataFrame(H).fillna(c); l = pd.DataFrame(L).fillna(c); at = (np.maximum(h, c.shift(1)) - np.minimum(l, c.shift(1))).ewm(alpha=1 / 22, min_periods=10).mean()
        _e = ((c < c.rolling(22, min_periods=10).max() - 3 * at) | (c < c.rolling(100, min_periods=50).mean())).to_numpy()
    return _e
_l = None
def last(t, s):
    global _l
    if _l is None: _l = np.maximum.accumulate(np.where(trd, np.arange(T)[:, None], 0), 0)
    return _l[t, s]
def stat(r, yrs=True):
    e = (1 + r).cumprod(); n = (r.index[-1] - r.index[0]).days / 365.25; c = e.iloc[-1] ** (1 / n) - 1; dd = (e / np.maximum(e.cummax(), 1) - 1).min(); sh = r.mean() / r.std() * 242 ** .5
    s = f"{c*100:6.1f} {sh:5.2f} {dd*100:6.1f}"
    y = (1 + r).groupby(r.index.year).prod() - 1
    b = (1 + y.drop(y.idxmax())).prod() ** (1 / max(n - 1, 1)) - 1
    return s + f" | noBest {b*100:5.1f}" + (" | " + " ".join(f"{v*100:.0f}" for v in y) if yrs else "")
def load(tag, w=.75):
    d = np.load(ME / "data/facts.npz"); P = np.load(ME / f"data/pred_{tag}.npy"); i, j = d["i"], d["j"]; day = pd.Series(i); pr = lambda v: pd.Series(v).groupby(day).rank(pct=True).to_numpy()
    s = np.full((T, len(names)), np.nan); s[i, j] = w * np.mean([pr(p) for p in P], 0) + (1 - w) * pr(np.nan_to_num(d["sg"], nan=-9)) if w < 1 else np.mean([pr(p) for p in P], 0)
    return s, d["br50"]
