"""Independent rebuild engine: facts -> ridge -> book. Written from the claim text, before reading the lab's learn/pool/chain code."""
import numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; D = H / "data"; LAB = H.parent / "reachable_asia/data"
NF = np.float32

def ff(a):
    i = np.where(np.isfinite(a), np.arange(len(a))[:, None], 0); np.maximum.accumulate(i, axis=0, out=i); return np.take_along_axis(a, i, 0)

def rsum(a, n):
    x = np.cumsum(np.nan_to_num(a), 0, dtype=np.float64); x[n:] = x[n:] - x[:-n].copy(); return x.astype(NF)

def load_yh(mkt, start):
    """close is split-adjusted; total return = (close + dividend) / last printed close, only from printed bars (volume > 0)."""
    suf = {"my": ".KL", "hk": ".HK"}[mkt]; P = {}
    for f in sorted((LAB / "yh").glob(f"*{suf}.parquet")):
        d = pd.read_parquet(f); d = d[(d.index >= start) & (d.close > 0)]
        if len(d) > 60: P[f.name[:-len(suf) - 8]] = d[~d.index.duplicated()]
    cnt = pd.concat([pd.Series(1, index=d.index[d.volume > 0]) for d in P.values()]).groupby(level=0).sum()
    dt = cnt.index[cnt > .2 * cnt.rolling(60, min_periods=1).median()]; N = sorted(P); A = {k: np.full((len(dt), len(N)), np.nan, NF) for k in ("o", "h", "l", "c", "val", "raw", "div")}
    for j, n in enumerate(N):
        d = P[n]; s = d.split.where(d.split > 0, 1.0); un = s[::-1].cumprod()[::-1].shift(-1).fillna(1.0)  # later splits undone: price seen that day
        div = d["div"].reindex(dt.union(d.index)).fillna(0).cumsum().reindex(dt); A["div"][:, j] = np.diff(div.to_numpy(), prepend=0)
        g = d[d.volume > 0].reindex(dt)
        for k, x in (("o", "open"), ("h", "high"), ("l", "low"), ("c", "close")): A[k][:, j] = g[x]
        A["val"][:, j] = g.close * g.volume; A["raw"][:, j] = g.close * un.reindex(dt)
    A["dt"], A["names"] = dt, np.array(N); return A

def finish(A, xd=None):
    """tr = total return index, ffilled; ret = daily total return"""
    c = ff(A["c"]); lag = np.vstack([c[:1], c[:-1]]); dv = np.nan_to_num(A["div"]); dv = np.where(dv < .6 * np.nan_to_num(lag), dv, 0)
    r = np.nan_to_num((c + dv) / lag - 1); r[0] = 0; A["ret"] = r.astype(NF); A["tr"] = np.cumprod(1 + r.astype(np.float64), 0); A["xd"] = dv > 0; A["cf"] = c; return A

def facts(A, extra=None):
    """yield (name, matrix); every row uses that day and earlier"""
    c, r, tr = A["cf"], A["ret"], A["tr"]; T, N = c.shape; seen = np.isfinite(c); lr = np.clip(np.log1p(np.maximum(r, -.99)), -1, 1); pr = np.isfinite(A["c"])
    def back(a, b):  # from b days ago to a days ago
        out = np.full((T, N), np.nan, NF); out[b:] = tr[b - a:T - a] / tr[:T - b] - 1; out[b:][~seen[:T - b]] = np.nan; return out
    yield "r5", back(0, 5); yield "r20", back(0, 20); yield "r60", back(0, 60); yield "r120_5", back(5, 120); yield "r250_20", back(20, 250)
    yield "vol60", np.sqrt(rsum(lr**2, 60)); yield "vol250", np.sqrt(rsum(lr**2, 250))
    t = pd.DataFrame(np.where(seen, tr, np.nan)); yield "hi250", (tr / t.rolling(250, min_periods=1).max().to_numpy()).astype(NF)
    yield "max20", pd.DataFrame(lr).rolling(20).max().to_numpy(NF); yield "up60", rsum(lr > 0, 60); yield "zero60", rsum(lr == 0, 60)
    v60 = rsum(A["val"], 60); yield "value", v60; yield "surge", rsum(A["val"], 5) / v60; yield "surge20", rsum(A["val"], 20) / rsum(A["val"], 250); yield "amihud", rsum(abs(lr), 60) / v60
    first = np.where(pr.any(0), pr.argmax(0), T); yield "age", (np.arange(T)[:, None] - first[None]).astype(NF); yield "traded60", rsum(pr, 60)
    lag = np.vstack([c[:1], c[:-1]]); gap = np.clip(np.nan_to_num(np.log(np.where(A["o"] > 0, A["o"], np.nan) / lag)), -.5, .5); yield "night60", rsum(gap, 60); yield "day60", rsum(lr - gap, 60)
    rg = A["h"] - A["l"]; yield "clpos20", rsum(np.where(rg > 0, (A["c"] - A["l"]) / np.where(rg > 0, rg, 1), .5), 20)
    yield "xd90", (rsum(A["xd"], 90) > 0).astype(NF); yield "xd260", rsum(A["xd"], 260)
    for k, v in (extra or {}).items(): yield k, v

def rows(A, U, every=2, extra=None):
    """long table of universe rows on every second day: ranks in [-.5,.5]"""
    T = len(A["cf"]); days = np.arange(260, T, every); I, J = np.nonzero(U[days]); n = np.bincount(I, minlength=len(days)); X, K = [], []
    for k, f in facts(A, extra):
        s = pd.Series(f[days][I, J]).replace([np.inf, -np.inf], np.nan); X.append(((s.groupby(I).rank() - .5) / n[I] - .5).fillna(0).to_numpy(NF)); K.append(k)
    return days, I, J, np.stack(X, 1), K

def scores(A, days, I, J, X, step, target, off, y0, lam=300.):
    """walk forward each January; a label counts only when it ended before the year began"""
    T = len(A["cf"]); yr = A["dt"].year.to_numpy(); sel = np.nonzero((days - days[0]) % step == off)[0]; m = np.isin(I, sel); i, j, x = I[m], J[m], X[m]; d = days[i]
    e, z = d + 1, d + 1 + step; ok = z < T; y = np.full(len(i), np.nan); y[ok] = A["tr"][z[ok], j[ok]] / A["tr"][e[ok], j[ok]] - 1
    if target == "ret": s = pd.Series(np.clip(y, None, .5)); y = (s - s.groupby(i).transform("mean")).to_numpy()
    else: g = pd.Series(y).groupby(i); y = (g.rank(pct=True) - .5).to_numpy()
    out = np.full(len(i), np.nan); B = {}
    for Y in range(y0, yr[-1] + 1):
        j0 = np.searchsorted(yr, Y); tr_ = np.isfinite(y) & (z < j0); te = (yr[d] == Y)
        if tr_.sum() < 500 or not te.any(): continue
        Q = x[tr_].astype(np.float64); b = np.linalg.solve(Q.T @ Q + lam * np.eye(Q.shape[1]), Q.T @ y[tr_]); out[te] = x[te] @ b; B[Y] = b
    return days[sel], i, j, d, out, B

def book(A, sig, cost, top=20, keep=50, gate=None, mult=1., delay=1, resize=True, log=None):
    """sig: list of (day, names sorted best first). Weights drift between rebalances; every weight change is charged; unprinted names do not trade.
    cost: matrix, or (buy, sell). resize=False: a held name is left to run and cut only above 1.5 times its share (what the lab does). A name whose listing ends (A['end']) turns to cash after its loss."""
    T, N = A["cf"].shape; w = np.zeros(N); out = np.zeros(T); c = A.get("can", np.isfinite(A["c"])); turn = 0.; ex = {d + delay: (d, s) for d, s in sig if d + delay < T}
    cb, cs = cost if isinstance(cost, tuple) else (cost, cost); end = A.get("end", np.full(N, T + 9))
    for t in range(min(ex) if ex else T, T):
        rt = A["ret"][t]; g = float(w @ rt)
        if log is not None: log.append((t, np.nonzero(w > 0)[0], w[w > 0].copy()))
        w = w * (1 + rt) / (1 + g); out[t] = g; w[end < t] = 0
        if t in ex:
            d0, s = ex[t]; tgt = np.zeros(N)
            if gate is None or gate[d0]:
                held = [n for n in s[:keep] if w[n] > 0][:top]; hs = set(held); new = [n for n in s[:top] if n not in hs][:max(0, top - len(held))]
                tgt[new] = 1 / top; tgt[held] = 1 / top if resize else np.where(w[held] > 1.5 / top, 1 / top, w[held])
            tgt = np.where(c[t], tgt, w); fr = tgt.sum()
            if fr > 1:
                f = c[t] & (tgt > (0 if resize else w)); tgt[f] *= max(0, 1 - (fr - 1) / tgt[f].sum()) if f.any() else 1
            dw = tgt - w; q = float(np.maximum(dw, 0) @ cb[t] + np.maximum(-dw, 0) @ cs[t]) * mult; out[t] = (1 + out[t]) * (1 - q) - 1; turn += abs(dw).sum(); w = tgt
    return out, turn

def stat(r):
    r = pd.Series(r).dropna(); e = (1 + r).cumprod(); yrs = (r.index[-1] - r.index[0]).days / 365.25; m = (1 + r).resample("ME").prod() - 1
    return dict(cagr=round(float(100 * (e.iloc[-1] ** (1 / yrs) - 1)), 2), sharpe=round(float(r.mean() / r.std() * 252**.5), 2), msharpe=round(float(m.mean() / m.std() * 12**.5), 2), dd=round(float(100 * (1 - e / e.cummax()).max()), 1))

def byyear(r): return ", ".join(f"{y} {100 * ((1 + g).prod() - 1):.0f}" for y, g in r.groupby(r.index.year))

def chain(V, y0, y1, since=2005):
    """V: date x version. Each year the version with the best mean/dev in earlier years."""
    P, pick = [], {}
    for y in range(y0, y1 + 1):
        h = V[(V.index.year < y) & (V.index.year >= since)]; b = (h.mean() / h.std()).fillna(-9).idxmax(); pick[y] = b; P.append(V.loc[V.index.year == y, b])
    return pd.concat(P), pick
