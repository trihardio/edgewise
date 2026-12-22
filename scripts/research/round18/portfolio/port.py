"""The frozen combinations (FREEZE.md). Usage: port.py  -> prints and writes out_port.txt, versions.csv, r2_daily.csv, weights_r2.csv"""
import numpy as np, pandas as pd
from pathlib import Path
from corr import load, stat, S6, ALL, A, Z
H = Path(__file__).resolve().parent
CAPU = dict(flow=.5, gapA=1., listing=.1, v10=1., altv4=1., hitB=1., hitA=1., v36=.2)       # money used by one unit
UMAX = dict(flow=2., gapA=1., listing=4., v10=1., altv4=1., hitB=1., hitA=1., v36=4.)
COST = dict(flow=.0015, gapA=.00175, listing=.0015, v10=.007, altv4=.007, hitB=.007, hitA=.007, v36=0.)
IDX = {"v10", "altv4", "hitB", "hitA"}
RAW = load("ret", a="2008-01-02"); R = RAW.fillna(0); R2X = load("ret2", a="2008-01-02").fillna(0)
G, LG, RK = (load(k, a="2008-01-02").ffill().fillna(0) for k in ("gross", "long", "risk"))
f = pd.read_parquet(H / "cache/flow.parquet"); MAJ = f.maj.reindex(R.index).fillna(0)
DAYS = R[A:].index; MS = [d for d in DAYS if d.day == 1]


def risk_state(names, cache={}):
    """Per month start: s (floored trailing daily std) and shrunk correlation, from data before that day."""
    k = tuple(names)
    if k not in cache:
        live = RAW[list(names)]; live = live.where(live.ffill().isna(), live.fillna(0)); out = {}
        for d in MS:
            h = live[:d - pd.Timedelta(days=1)]; t = h.tail(365); n = t.notna().sum()
            s = np.maximum(t.std(), .5 * h.std()).where(n >= 90); C = t.rolling(5).sum().corr(min_periods=90).fillna(0).to_numpy() * .5
            np.fill_diagonal(C, 1.); out[d] = (s.to_numpy(), C)
        cache[k] = out
    return cache[k]


def erc(C):
    x = np.ones(len(C))
    for _ in range(300): x = np.sqrt(x / (C @ x).clip(1e-9)); x /= x.sum()
    return x


def limits(w, names):
    """Unit limits, then money: gapA takes what the others leave."""
    w = {n: min(w[n], UMAX[n]) for n in names}; o = sum(w[n] * CAPU[n] for n in names if n != "gapA")
    if o > 1: w = {n: v / o if n != "gapA" else v for n, v in w.items()}; o = 1.
    if "gapA" in w: w["gapA"] = min(w["gapA"], 1 - o)
    return [w[n] for n in names]


def weights(rule, B, names, ret):
    st = risk_state(names); W = pd.DataFrame(0., DAYS, names); base = None
    for d in MS:
        s, C = st[d]; ok = np.isfinite(s); w = np.zeros(len(names)); x = np.ones(ok.sum()) / ok.sum() if rule == "R1" else erc(C[np.ix_(ok, ok)])
        w[ok] = x * B / 365 ** .5 / s[ok]
        W.loc[d:] = limits(dict(zip(names, w)), names)
    if rule == "R3":
        T = B / 2; base = (W * ret[names]).sum(axis=1); v = base.rolling(60).std() * 365 ** .5; W3 = W.copy()
        for d in MS:
            q = v.get(d - pd.Timedelta(days=1), np.nan); W3.loc[d:] = limits(dict(zip(names, W.loc[d].to_numpy() * (min(2., T / q) if q > 0 else 1.))), names)
        W = W3
    return W


def run(W, ret, names, brake=False, caps=(), count="gross", cost=1.):
    """Daily returns of the book. caps: any of alts, majors, idx, openrisk, halt."""
    n = list(names); w = W.to_numpy(); r = ret.loc[DAYS, n].to_numpy(); g = G.loc[DAYS, n].to_numpy(); E = g if count == "gross" else LG.loc[DAYS, n].to_numpy()
    k = RK.loc[DAYS, n].to_numpy(); mj = MAJ.loc[DAYS].to_numpy() * (1 if count == "gross" else .5); c = np.array([COST[x] for x in n]) * cost
    F = np.ones_like(w); cx = [i for i, x in enumerate(n) if x in ("flow", "gapA", "listing")]; ix = [i for i, x in enumerate(n) if x in IDX]; stp = [i for i, x in enumerate(n) if x in IDX or x == "listing"]
    m = w[:, n.index("flow")] * mj if "flow" in n else 0 * w[:, 0]
    if "alts" in caps: a = (w * E)[:, cx].sum(1) - m; F[:, cx] *= np.minimum(1, .15 / np.maximum(a, 1e-9))[:, None]
    if "majors" in caps and "flow" in n: F[:, n.index("flow")] *= np.minimum(1, .30 / np.maximum(m, 1e-9))
    if "idx" in caps and ix: F[:, ix] *= np.minimum(1, .60 / np.maximum((w * E)[:, ix].sum(1), 1e-9))[:, None]
    if "openrisk" in caps and stp: F[:, stp] *= np.minimum(1, .05 / np.maximum((w * F * k)[:, stp].sum(1), 1e-9))[:, None]
    F[1:] = F[:-1].copy(); u = w * F                         # exposure known at the prior close. A cap means trades not opened, so F is charged no cost
    out = np.zeros(len(u)); eq = 1.; hist = [1.]; prev = np.zeros(len(n)); off = 0; peak = 1.
    for t in range(len(u)):
        z = 1.
        if brake: p = max(hist[-365:]); z = float(np.clip(1 - .75 * (1 - eq / p - .05) / .07, .25, 1.))
        if "halt" in caps:
            if off: z = 0.; off -= 1; peak = eq if off == 0 else peak
            elif eq < .85 * peak: z = 0.; off = 29
        x = u[t] * z; out[t] = (x * r[t]).sum() - (abs(w[t] * z - prev) * g[t] * c).sum(); eq *= 1 + out[t]; hist.append(eq); peak = max(peak, eq); prev = w[t] * z
    return pd.Series(out, DAYS)


# ── bootstrap: the same month draws for every series, so comparisons are paired ──
rng = np.random.default_rng(18); PER = DAYS.tz_localize(None).to_period("M"); NM = PER.nunique(); NP = 4000
DR = {1: rng.integers(0, NM, (NP, NM)), 3: (rng.integers(0, NM, (NP, NM // 3 + 1))[:, :, None] + np.arange(3)).reshape(NP, -1)[:, :NM] % NM}
CODE, DOM = PER.factorize()[0], DAYS.day.to_numpy() - 1


def boot(x, blk=1):
    m = np.zeros((NM, 31)); m[CODE, DOM] = np.log1p(x.to_numpy()); s1, s2 = np.zeros(NM), np.zeros(NM); v = x.to_numpy(); np.add.at(s1, CODE, v); np.add.at(s2, CODE, v * v)
    n = np.bincount(CODE); i = DR[blk]; N = n[i].sum(1); mu = s1[i].sum(1) / N; sd = np.sqrt(s2[i].sum(1) / N - mu ** 2)
    p = np.cumsum(m[i].reshape(NP, -1).astype(np.float32), axis=1); dd = 1 - np.exp((p - np.maximum(np.maximum.accumulate(p, axis=1), 0)).min(1))
    return dict(sr=mu / np.maximum(sd, 1e-12) * 365 ** .5, yr=100 * (np.exp(p[:, -1] * 365 / N) - 1), dd=100 * dd)


def cut(names, h):
    """Sleeve returns with the mean cut (measured on the whole window). H0, H50, H50+."""
    r = R.copy(); mu = R.loc[DAYS].mean()
    for n in names: r.loc[DAYS, n] -= mu[n] * {"H0": 0, "H50": .5, "H50+": .75 if n in ("v10", "altv4") else .5}[h]
    return r


def book(rule, B, names=S6, h="H0", ret=None, **kw):
    ret = cut(names, h) if ret is None else ret; W = weights(rule, B, names, R)   # weights use real volatility only
    return run(W, ret, names, brake=rule == "R3", **kw)


def single(n, u, h="H0"): return cut([n], h).loc[DAYS, n] * u


def solve(fn, hi, dd):
    """Largest size whose bootstrap 95th percentile drawdown is at most dd."""
    q = lambda b: np.percentile(boot(fn(b))["dd"], 95)
    if q(hi) <= dd: return hi, True
    lo = 0.
    for _ in range(11):
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if q(mid) <= dd else (lo, mid)
    return lo, False


def row(x):
    b = boot(x); s = stat(x); p = lambda k, *q: "/".join(f"{v:.1f}" for v in np.percentile(b[k], q))
    return dict(yr=round(s["yr"], 1), vol=round(s["vol"], 1), sr=round(s["sr"], 2), dd=round(s["dd"], 1), yr5_50_95=p("yr", 5, 50, 95), sr5_95=p("sr", 5, 95), dd50_95=p("dd", 50, 95), loss_yr=round(100 * (b["yr"] < 0).mean(), 1))
