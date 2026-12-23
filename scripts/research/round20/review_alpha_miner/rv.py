"""Reviewer's own formula miner, written from the claim text before opening the lab's code. Own facts, own grammar, own book."""
import ctypes, sys, time, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
LIB = ctypes.CDLL("data/rv.so"); f4 = np.float32
D = pd.date_range("2020-01-01", "2026-12-21", tz="UTC")
MAJ = {"BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"}
rd = lambda k: pd.read_parquet(f"data/{k}.parquet").to_numpy(f4, copy=True)  # noqa: E731
cols = list(pd.read_parquet("data/close.parquet").columns)
def p(a): return a.ctypes.data_as(ctypes.c_void_p)
def C(a): return np.ascontiguousarray(a, f4)
def rnk(x, u): o = np.empty_like(x); LIB.rnk(p(x), p(u), p(o), *x.shape); return o
def roll(x, w, k=0): o = np.empty_like(x); LIB.roll(p(x), p(o), *x.shape, int(w), int(k)); return o
def corr(a, b, w): o = np.empty_like(a); LIB.corr(p(a), p(b), p(o), *a.shape, int(w)); return o
def ema(x, a): o = np.empty_like(x); LIB.ema(p(x), p(o), *x.shape, ctypes.c_float(a)); return o
def lag(x, n): o = np.full_like(x, np.nan); o[n:] = x[:-n]; return o


def panel(pool=150, pos="asis", kind="all"):
    np.seterr(all="ignore")
    cl, op, hi, lo, qv = (rd(k) for k in ("close", "open", "high", "low", "qv"))
    r1 = np.log(cl / lag(cl, 1)); mq = pd.DataFrame(qv).rolling(30, min_periods=20).median().to_numpy(f4)
    alive = np.isfinite(cl); age = np.cumsum(alive, 0).astype(f4)
    rk = pd.DataFrame(np.where(alive & (age >= 30), mq, np.nan)).rank(axis=1, ascending=False, method="first").to_numpy()
    u = (rk <= pool); vol = np.maximum(roll(C(r1), 30, 2), .01); vol[~np.isfinite(vol)] = np.nan
    n1, n2 = lag(op, -1) if False else np.vstack([op[1:], np.full((1, op.shape[1]), np.nan, f4)]), np.vstack([op[2:], np.full((2, op.shape[1]), np.nan, f4)])
    lastc = pd.DataFrame(cl).ffill().to_numpy(f4)
    c1 = np.vstack([cl[1:], np.full((1, op.shape[1]), np.nan, f4)])
    ret = np.where(np.isfinite(n2), n2 / n1 - 1, c1 / n1 - 1)                 # a coin that dies is closed at its last close
    fp = np.nan_to_num(np.vstack([rd("fpay")[1:], np.zeros((1, op.shape[1]), f4)]))
    net = np.nan_to_num(ret - fp).astype(f4)
    F = {"r1": r1, "rng": np.log(hi / lo), "clv": (cl - lo) / np.where(hi > lo, hi - lo, np.nan), "qv": np.log(qv + 1), "size": np.log(mq + 1), "age": np.log(age),
         **{k: rd(k) for k in ("rv", "skew", "r_asia", "r_eu", "r_us", "q_us", "illiq")}, "surge": np.log(qv / mq), "vol30": vol}
    if kind != "new": F |= {k: rd(k) for k in ("flow", "fl_us", "fl_asia", "fund", "prem")}
    F["sshare"] = np.log((rd("spot") + 1) / (qv + 1))
    if pos != "none":
        o = rd("oi") * np.nan if False else rd("oi")
        P = {"oi": np.log(o), "oiqv": np.log(rd("oiv") / mq), "ls": np.log(rd("ls")), "tta": np.log(rd("tta")), "ttp": np.log(rd("ttp"))}
        if pos == "mask":                                                     # files were fetched for coins that at some point entered the top 100
            seen = rk <= 100
            for k in P: P[k] = np.where(seen, P[k], np.nan)
        F |= P
    F = {k: C(np.where(np.isfinite(v), v, np.nan)) for k, v in F.items()}
    mk = np.nanmean(np.where(u, r1, np.nan), 1); br = np.nanmean(np.where(u, np.where(np.isfinite(r1), r1 > 0, np.nan), np.nan), 1)
    btc = r1[:, cols.index("BTCUSDT")]
    fz = np.nanmean(np.where(u, rd("fund"), np.nan), 1); dv = np.log(np.nansum(np.where(u, qv, 0), 1) + 1)
    s = lambda x, a: pd.Series(x).rolling(a, min_periods=a // 2).mean()  # noqa: E731
    M = {"trend20": s(mk, 20), "trend60": s(mk, 60), "btc20": s(btc, 20), "breadth": s(br, 10) - .5, "calm": s(np.abs(mk), 60) - s(np.abs(mk), 7), "volume": pd.Series(dv).diff(14)}
    if kind != "new": M["fund"] = s(fz, 7) - s(fz, 60)
    M = {k: np.sign(np.nan_to_num(v.to_numpy(f4)))[:, None] for k, v in M.items()}
    cost = np.array([.0007 if c in MAJ else .0015 for c in cols], f4)
    return dict(F=F, M=M, u=np.ascontiguousarray(u.astype(np.uint8)), iv=C(np.where(u, 1 / vol, np.nan)), net=C(net), cost=cost, rk=rk, op=op, vol=vol)


W = (3, 5, 10, 20, 40, 60)
def tree(g, F, M, depth=0):
    x = g.random()
    if depth >= 3 or x < .15 + .15 * depth: return ("L", str(g.choice(F)))
    w = int(g.choice(W))
    if x < .60: return (str(g.choice(["mean", "chg", "z", "sd", "ema", "rank"])), w, tree(g, F, M, depth + 1))
    if x < .90: return (str(g.choice(["add", "sub", "mul", "corr", "resid", "gate"])), w, tree(g, F, M, depth + 1), tree(g, F, M, depth + 1))
    return ("state", str(g.choice(M)), tree(g, F, M, depth + 1))


def ev(t, P):
    k, u = t[0], P["u"]
    if k == "L": return P["F"][t[1]]
    if k == "state": return ev(t[2], P) * P["M"][t[1]]                          # sign flips with the market state
    x, w = ev(t[2], P), t[1]
    if k == "mean": return roll(x, w)
    if k == "z": return roll(x, w, 1)
    if k == "sd": return roll(x, w, 2)
    if k == "chg": return x - lag(x, w)
    if k == "ema": return ema(x, 2 / (w + 1))
    if k == "rank": return rnk(C(x), u)
    y = ev(t[3], P)
    if k == "corr": return corr(C(x), C(y), w)
    a, b = rnk(C(x), u), rnk(C(y), u)
    if k == "add": return a + b
    if k == "sub": return a - b
    if k == "mul": return a * b
    if k == "gate": return np.where(b > 0, a, np.where(np.isfinite(b), 0, np.nan)).astype(f4)
    n = np.isfinite(a) & np.isfinite(b); a0, b0 = np.where(n, a, 0), np.where(n, b, 0)
    beta = (a0 * b0).sum(1) / np.maximum((b0 * b0).sum(1), 1e-6)
    return np.where(n, a - beta[:, None] * b, np.nan).astype(f4)


def weights(t, H, P):
    s = rnk(C(ev(t, P)), P["u"]); w = np.empty_like(s); LIB.book(p(s), p(P["iv"]), p(w), *s.shape, int(H)); return w
def pnl(w, P):
    g, k = np.empty(len(w), f4), np.empty(len(w), f4); LIB.pnl(p(w), p(P["net"]), p(P["cost"]), p(g), p(k), *w.shape); return g, k


def mine(P, seed, n):
    g = np.random.default_rng(seed); F, M = sorted(P["F"]), sorted(P["M"]); out, G, K = [], [], []
    while len(out) < n:
        t, H = tree(g, F, M), int(g.choice([3, 7, 14, 28]))
        w = weights(t, H, P)
        if (np.abs(w).sum(1)[300:] > 0).mean() < .7: continue                  # formula mostly undefined
        a, b = pnl(w, P); out.append((t, H)); G.append(a); K.append(b)
    return out, np.array(G), np.array(K)


def pick(P, forms, G, K, years=range(2022, 2027), tops=(40, 100, 300)):
    """Each January, on five-day blocks since October 2020 that ended before it. Returns the book's target weights."""
    T = len(D); a = D.searchsorted(pd.Timestamp("2020-10-01", tz="UTC")); need = {}
    for y in years:
        z = D.searchsorted(pd.Timestamp(f"{y}-01-01", tz="UTC")) - 3; m = (z - a) // 5          # last return used ends two opens after its weight day
        g, k = (x[:, z - 5 * m:z].reshape(len(x), m, 5).sum(2) for x in (G, K))
        sd = g.std(1) + 1e-9; score = (np.abs(g.mean(1)) - .2 * k.mean(1)) / sd; sg = np.sign(g.mean(1))
        Z = (g - g.mean(1, keepdims=True)) / sd[:, None] * sg[:, None] / np.sqrt(m); got = []
        for i in np.argsort(-score):
            if len(got) >= max(tops) or score[i] <= 0: break
            if not got or (Z[got] @ Z[i]).max() < .6: got.append(i)
        for r, i in enumerate(got):
            c = sum(1 / min(q, len(got)) for q in tops if r < q) / len(tops)
            need.setdefault(i, []).append((y, sg[i] / sd[i] * c))
    B = np.zeros((T, len(cols)), f4)
    for i, use in need.items():
        w = weights(*forms[i], P)
        for y, c in use:                                                      # decisions from 31 December on (trade 1 January 00:00)
            s, e = (D.searchsorted(pd.Timestamp(f"{q}-01-01", tz="UTC")) - 1 for q in (y, y + 1)); e = T if y == max(years) else e
            B[s:e] += c * w[s:e]
    return B


def smooth(B, n=5): return pd.DataFrame(B).rolling(n, min_periods=1).mean().to_numpy(f4)
def scale(B, s):                                                              # about 1x gross: divide by the average gross so far (one year window)
    g = np.abs(B).sum(1); a = pd.Series(np.where(g > 0, g, np.nan)).rolling(250, min_periods=1).mean().to_numpy(); return np.nan_to_num(B / a[:, None]).astype(f4)
def series(B, P, mult=1):
    g, k = pnl(C(B), P); r = pd.Series(g - mult * k, D + pd.Timedelta(days=1)); return r   # dated by the day the return is earned
def stat(r, a="2022-01-01", b="2026-12-01"):
    x = r[(r.index >= pd.Timestamp(a, tz="UTC")) & (r.index < pd.Timestamp(b, tz="UTC"))]; e = (1 + x).cumprod()
    yr = "  ".join(f"{y}:{100 * ((1 + v).prod() - 1):+.0f}" for y, v in x.groupby(x.index.year))
    return dict(sr=x.mean() / x.std() * 365 ** .5, cagr=100 * (e.iloc[-1] ** (365 / len(x)) - 1), dd=100 * (1 - e / e.cummax()).max(), years=yr)
def show(nm, r, **k): s = stat(r, **k); print(f"{nm:34} sr {s['sr']:5.2f} cagr {s['cagr']:6.1f} dd {s['dd']:5.1f} | {s['years']}", flush=True); return s
