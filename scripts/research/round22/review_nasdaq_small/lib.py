"""Review's own ranking, book and yearly choice."""
import numpy as np, pandas as pd, warnings; from pathlib import Path
warnings.simplefilter("ignore")
H = Path(__file__).resolve().parent; W = H / "data"; ROOT = H.parents[3]
Z = np.load(W / "paths.npz"); days, IWM, SPY, PL, PH = (Z[k] for k in ("days", "IWM", "SPY", "L", "has")); T = len(days); yr = days.astype("datetime64[Y]").astype(int) + 1970
LI = np.r_[0, np.cumsum(np.log1p(IWM))]
x = pd.read_csv(ROOT / "data/cache/learn/fundamentals/fred-DTB3.csv"); x = pd.Series(pd.to_numeric(x.iloc[:, 1], errors="coerce").values, pd.to_datetime(x.iloc[:, 0]).values).ffill()
BILL = x.reindex(pd.to_datetime(days), method="ffill").shift(1).bfill().values / 100 / 252
def load():
    e = pd.read_parquet(W / "ev.parquet"); e["row"] = np.arange(len(e)); return e
def spread(e):
    """floor: median of the size half over events of the previous 250 sessions; missing = that median"""
    m = np.full(len(e), np.nan); g = (e.cap >= 1e8).values.astype(int)
    for b in (0, 1):
        s = np.flatnonzero((g == b) & e.hs.notna().values); s = s[np.argsort(e.k.values[s], kind="stable")]; k = e.k.values[s]; h = e.hs.values[s]
        u = np.flatnonzero(g == b); a = np.searchsorted(k, e.k.values[u] - 250); z = np.searchsorted(k, e.k.values[u]); m[u] = [np.median(h[i:o]) if o - i > 30 else np.nan for i, o in zip(a, z)]
    e["med"] = pd.Series(m).fillna(np.nanmedian(m[:5000])).values; return np.fmax(e.hs.values, e.med.values)
def path_ret(e, col="e1", hold=21):
    """growth from the entry close to `hold` sessions later (nan when the data end first)"""
    a = e[col].values - e.k.values; ok = (e[col].values >= 0) & (e[col].values + hold < T); r = np.full(len(e), np.nan); i = e.row.values; r[ok] = PL[i[ok], a[ok] + hold] - PL[i[ok], a[ok]]; return np.expm1(r)
def features(e):
    ld = np.log(np.maximum(e.dv20.values, 1e3)); X = np.column_stack([e.jump, e.jump / e.sd60, e.r5, e.r21, e.r63, e.r126, e.r252, np.log(e.sd60), np.log(e.cap), np.log(e.p0), ld - np.log(e.cap), np.log(np.maximum(e.dvk.values, 1e3)) - ld, e.s, e.hi52]); return X
def score(e, X, lam=1.0, first=2013, col="e1", targets=(21, 42)):
    """ridge fitted each January on jumps whose 42 sessions had closed; target = excess over IWM, z-scored inside its quarter (training rows only)"""
    en = e[col].values; Y = []
    for h in targets:
        r = path_ret(e, col, h); b = np.expm1(LI[np.minimum(en + h, T - 1) + 1] - LI[np.clip(en, 0, T - 1) + 1]); Y.append(np.clip(r - b, -1, 2))
    Y = np.array(Y).T; qk = pd.PeriodIndex(pd.to_datetime(e.day), freq="Q").astype(str).values; out = np.full(len(e), np.nan); hmax = max(targets); keep = {}
    for y in range(first, 2027):
        s0 = np.flatnonzero(yr == y)[0]; tr = (en >= 0) & (en + hmax < s0) & np.isfinite(Y).all(1); te = yr[e.k.values] >= y - 1
        A = X[tr]; med = np.nanmedian(A, 0); lo, hi = np.nanpercentile(A, 1, 0), np.nanpercentile(A, 99, 0); f = lambda B: np.clip(np.where(np.isfinite(B), B, med), lo, hi); mu, sd = f(A).mean(0), f(A).std(0)
        t = pd.DataFrame(Y[tr]).groupby(qk[tr]).transform(lambda v: (v - v.mean()) / (v.std() + 1e-9)).fillna(0).values.mean(1); B = (f(A) - mu) / sd
        w = np.linalg.solve(B.T @ B + lam * np.eye(B.shape[1]), B.T @ (t - t.mean())); keep[y] = w; sc = (f(X[te]) - mu) / sd @ w; i = np.flatnonzero(te); k = e.k.values[i]; o = np.argsort(k, kind="stable"); i, k, sc = i[o], k[o], sc[o]
        for n in np.flatnonzero(yr[k] == y):
            a = np.searchsorted(k, k[n] - 250); b = np.searchsorted(k, k[n]);
            if b - a >= 50: out[i[n]] = (sc[a:b] < sc[n]).mean()
    return out, keep
def book(e, sel, order, hold, slots, col="e1", cm=1.0, loss=-.5, d0=None, trades=False, unex=None):
    """equal slots of the account, bought at the close of e[col], sold at the first printed close `hold` sessions later or at the last print; daily net returns and invested share"""
    s = np.flatnonzero(sel & (e[col].values >= 0)); en = e[col].values[s]; o = np.lexsort((-order[s], en)); s, en = s[o], en[o]; ptr = 0; ro = e.row.values; K = e.k.values; J = e.j.values; LAST = e["last"].values; cost = (e.s.values + .0005) * cm; un = e.unex.values if unex is None else unex
    d0 = en.min() if d0 is None else d0; ptr = np.searchsorted(en, d0); eq = 1.0; cash = 1.0; pos = {}; ret = np.zeros(T); inv = np.zeros(T); tr = []; skipped = 0
    for t in range(d0, T):
        c0 = eq; cash *= 1 + BILL[t]; val = 0.0
        for j in list(pos):
            i, v0, a, tgt = pos[j]; off = t - K[i]; L = PL[ro[i]]; hs = PH[ro[i]]; g = np.exp(L[min(off, len(L) - 1)] - L[a - K[i]]); v = v0 * g
            if t > LAST[i]: v *= (1 + loss) if un[i] else 1.0
            if t > LAST[i] or (t >= tgt and (hs[min(off, len(L) - 1)] or t >= tgt + 10)): cash += v * (1 - cost[i]); tr.append((i, a, t, v / v0 * (1 - cost[i]) * (1 - cost[i]) - 1)); del pos[j]
            else: val += v; pos[j] = (i, v0, a, tgt)
        while ptr < len(s) and en[ptr] == t:
            i = s[ptr]; ptr += 1
            if J[i] in pos: continue
            if len(pos) >= slots: skipped += 1; continue
            x = min((cash + val) / slots, cash)
            if x <= 0: continue
            cash -= x; v = x * (1 - cost[i]); pos[J[i]] = (i, v, t, t + hold); val += v
        eq = cash + val; ret[t] = eq / c0 - 1; inv[t] = val / eq
    return (ret, inv, tr) if trades else (ret, inv)
def hedge(ret, inv, cm=1.0):
    w = np.r_[0, inv[:-1]]; ch = np.abs(np.diff(np.r_[0, inv])); return ret - w * IWM - ch * .00005 * cm - w * .005 / 252
def st(r):
    v = np.cumprod(1 + r); dd = (v / np.maximum.accumulate(np.r_[1, v])[1:] - 1).min(); return dict(cagr=100 * (v[-1] ** (252 / len(r)) - 1), sh=r.mean() / r.std() * 252 ** .5, dd=100 * dd)
def years(r, a): return " ".join(f"{100 * (np.prod(1 + r[yr[a:] == y]) - 1):.0f}" for y in range(yr[a], 2027))
A0 = np.flatnonzero(yr == 2016)[0]; S0 = np.flatnonzero(yr == 2015)[0]
def roll(B, top=5, B2=None):
    """each January the `top` versions with the best Sharpe since 2015 trade the next year in equal parts. B2: books traded when the choice is made on B"""
    out = np.zeros(T); ch = {}
    for y in range(2016, 2027):
        a = np.flatnonzero(yr == y); q = B[:, S0:a[0]]; sh = q.mean(1) / (q.std(1) + 1e-12); u = np.argsort(-sh)[:top]; ch[y] = u; out[a] = (B if B2 is None else B2)[u][:, a].mean(0)
    return out[A0:], ch
def line(nm, r): s = st(r); x = np.arange(len(r)) + A0; w = yr[x] != 2023; print(f"{nm:44s} {s['cagr']:5.1f}% Sh {s['sh']:.2f} (over bills {((r - BILL[A0:]).mean() / r.std() * 252 ** .5):.2f}) dd {s['dd']:.0f}  ex23 {st(r[w])['cagr']:.1f} | {years(r, A0)}", flush=True)
