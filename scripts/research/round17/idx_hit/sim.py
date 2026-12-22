"""Event simulator for hit-rate exits, vectorised over signals. Fill model in ROUTES.md."""
from __future__ import annotations
import os, sys
from pathlib import Path
HIT = Path(__file__).resolve().parent
sys.path.insert(0, str(HIT.parent / "idx"))
from lib import *
from book import prep

START, END = "2005-01-01", "2020-01-01"


def setup(sealed=False):
    m = load(sealed); f = feats(m); P = prep(m)
    hh, l, pc = P["H"], P["L"], np.vstack([np.full(P["C"].shape[1], np.nan), P["Cf"][:-1]])
    tr = pd.DataFrame(np.fmax(hh - l, np.fmax(abs(hh - pc), abs(l - pc))))
    P["a14"] = tr.ewm(alpha=1 / 14, min_periods=14, ignore_na=True).mean().to_numpy(float) / P["Cf"]     # share of price
    P["copy"] = P["O"] == P["C"]
    return m, f, P


def sim(P, S, a, b, tp=None, tp_atr=None, sl_atr=None, sl=None, T=20, exitm=None, k=1.0, be_after=None, part=None, tp_free=False, nonoverlap=True, seq=None):
    """S: bool signal matrix (close of t). tp/sl: fraction of the entry price before costs; *_atr: ATR14 multiples at the signal.
    exitm: bool matrix, close-based exit, sold next open (checked from the entry day's close). part=(fraction, atr): sell that part
    at the first target, rest runs on with the stop at entry when be_after. T: sessions held at most, then next open.
    tp_free: the target leg pays no slippage tick (the resting-order reading). Returns one row a trade."""
    idx = P["idx"]; n, s = P["C"].shape
    ia, ib = idx.searchsorted(pd.Timestamp(a)), idx.searchsorted(pd.Timestamp(b))
    t, j = np.where(S[ia:max(ib - 1, ia)]); t = t + ia                 # entry t+1 < ib
    e = t + 1
    ok = np.isfinite(P["O"][e, j]) & ~P["ara"][e, j]; t, j, e = t[ok], j[ok], e[ok]
    if not len(t): return pd.DataFrame()
    raw = P["O"][e, j]; at = P["a14"][t, j]
    tgt = raw * (1 + (tp if tp is not None else tp_atr * at if tp_atr is not None else np.inf))
    stp = raw * (1 - (sl if sl is not None else sl_atr * at if sl_atr is not None else np.inf)); stp = np.maximum(stp, 0)
    W = T + 1                                                          # offsets 0..T: entry day .. time-exit session
    off = np.arange(W); r = np.minimum(e[:, None] + off, n - 1); past = e[:, None] + off >= n
    G = lambda x: x[r, j[:, None]]
    O, H, L, Cl, tk = G(P["O"]), G(P["H"]), G(P["L"]), G(P["Cf"]), G(P["tick"]); ns = G(P["nosell"]); live = np.isfinite(O) & ~past
    sellable = live & ~ns
    # stop: entry day counts only when its open is not a copy of the close
    trig = live & (L <= stp[:, None]); trig[:, 0] &= ~G(P["copy"])[:, 0]; hs = trig & sellable
    ht = live & (H >= tgt[:, None] * (1 + tk)); ht[:, 0] = False
    qx = np.zeros_like(hs)                                             # market exit at the open of offset o
    if exitm is not None: qx[:, 1:] = G(exitm)[:, :-1]
    qx[:, 1:] |= (trig & ns)[:, :-1]                                   # stop touched while locked: out at the next open that trades
    qx[:, T:] = True
    qx = np.maximum.accumulate(qx, axis=1) & sellable; qx[:, 0] = False
    INF = 10 ** 6; first = lambda q: np.where(q.any(1), q.argmax(1), INF)
    fs, ft, fx = first(hs), first(ht), first(qx)
    # past the window while locked or not trading: walk on
    end = np.minimum(np.minimum(fs, ft), fx); why = np.where(fx <= np.minimum(fs, ft), 2, np.where(fs <= ft, 0, 1))
    i = np.arange(len(t)); o = np.minimum(end, T)
    px = np.where(why == 2, O[i, o], np.where(why == 0, np.fmin(stp, O[i, o]), np.fmax(tgt, O[i, o])))
    x = e + o; tkx = tk[i, o]
    for q in np.where(end == INF)[0]:                                  # window ran out unsold
        c = e[q] + T; jj = j[q]
        while c < n and not (np.isfinite(P["O"][c, jj]) and not P["nosell"][c, jj]): c += 1
        if c < n: px[q], x[q], why[q], tkx[q] = P["O"][c, jj], c, 2, P["tick"][c, jj]
        else: px[q], x[q], why[q], tkx[q] = P["Cf"][n - 1, jj], n - 1, 3, P["tick"][n - 1, jj]
    cost = raw * (1 + k * P["tick"][e, j]) * (1 + k * BUY_FEE)
    slip = np.where((why == 1) & tp_free, 0, tkx)
    net = px * (1 - k * slip) * (1 - k * SELL_FEE) / cost - 1
    d = pd.DataFrame(dict(t=t, j=j, e=e, x=x, why=why, pct=100 * net, gross=100 * (px / raw - 1), atr=100 * at, stop=100 * (1 - stp / raw)))
    if nonoverlap:
        d = d.sort_values(["j", "t"], kind="stable"); keep = np.zeros(len(d), bool); lj, lx = -1, -1
        for q, (jj, tt, xx) in enumerate(zip(d.j.to_numpy(), d.t.to_numpy(), d.x.to_numpy())):
            if jj != lj or tt >= lx: keep[q] = True; lj, lx = jj, xx
        d = d[keep].sort_values(["t", "j"], kind="stable")
    d["day"] = idx[d.e]; d["days"] = d.x - d.e
    return d.reset_index(drop=True)


def boot(d, by="day", B=1000, seed=7):
    """5th percentile of the mean trade when whole entry days (or months) are resampled."""
    if len(d) < 5: return np.nan
    g = d.groupby(d.day if by == "day" else d.day.dt.to_period("M")).pct.agg(["sum", "count"]).to_numpy(float)
    r = np.random.default_rng(seed).integers(0, len(g), (B, len(g))); return float(np.percentile(g[r, 0].sum(1) / g[r, 1].sum(1), 5))


def be(p):
    w, l = p[p > 0].mean(), -p[p <= 0].mean(); return 100 * l / (w + l) if np.isfinite(w) and np.isfinite(l) else np.nan


def summ(d, years):
    if not len(d): return dict(n=0)
    p = d.pct; return dict(n=len(d), yr=len(d) / years, win=100 * (p > 0).mean(), be=be(p), net=p.mean(), med=p.median(), p5=boot(d), aw=p[p > 0].mean(), al=p[p <= 0].mean(), days=d.days.mean())


def line(name, P, S, years=15.0, a=START, b=END, log=True, **kw):
    """One version: odd and even quarters by entry day, all, and 2x cost."""
    d = sim(P, S, a, b, **kw); z = dict(name=name)
    if not len(d): return z | dict(n=0), d
    o = odd(d.day); d2 = sim(P, S, a, b, k=2.0, **kw)
    for tag, q in (("o", d[o]), ("e", d[~o])):
        x = summ(q, years / 2); z |= {f"{c}_{tag}": x.get(c, np.nan) for c in ("yr", "win", "be", "net", "p5")}
    x = summ(d, years); z |= {c: x[c] for c in ("n", "yr", "win", "be", "net", "med", "p5", "aw", "al", "days")}; z["net2x"] = d2.pct.mean(); z["o2x"] = d2.pct[odd(d2.day)].mean(); z["p5m"] = boot(d, "m")
    if log: logv(z, kw)
    return z, d


def logv(z, kw):
    p = HIT / "versions.csv"; new = not p.exists(); cols = "name n yr win be net med p5 p5m net2x days win_o be_o net_o p5_o yr_o win_e be_e net_e p5_e yr_e".split()
    with p.open("a") as fh:
        if new: fh.write(",".join(cols) + ",params\n")
        fh.write(",".join(str(z.get("name")) if c == "name" else f"{z.get(c, np.nan):.3f}" for c in cols) + ',"' + str({a: v for a, v in kw.items() if not isinstance(v, np.ndarray)}).replace('"', "'") + '"\n')


def show(rows, cols="name n yr_o win_o be_o net_o p5_o win_e be_e net_e p5_e days net2x p5m".split()):
    q = pd.DataFrame(rows); print(q[[c for c in cols if c in q]].round(2).to_string(index=False))


def _check():
    """Hand-made bars: target needs a tick through and never on the entry day; a gap stop fills at the open; time exit at the open."""
    n = 8; O = np.full((n, 1), 1000.); H = O.copy(); L = O.copy(); C = O.copy(); C[:] = 1001
    def go(**kw):
        P = dict(O=O, H=H, L=L, C=C, Cf=C, ara=np.zeros((n, 1), bool), nosell=NS, a14=np.full((n, 1), .02), tick=np.full((n, 1), .005), copy=O == C, idx=pd.bdate_range("2010-01-01", periods=n))
        S = np.zeros((n, 1), bool); S[0] = True; return sim(P, S, "2009-01-01", "2030-01-01", **kw).iloc[0]
    NS = np.zeros((n, 1), bool); H[1] = 1100; r = go(tp=.05, sl=.05, T=3); assert r.why == 2 and r.x == 4, r
    H[1] = 1000; H[2] = 1050; r = go(tp=.05, T=3); assert r.why == 2                     # touched, not traded through
    H[2] = 1056; r = go(tp=.05, T=3); assert r.why == 1 and r.x == 2 and abs(r.gross - 5) < 1e-9
    L[2] = 940; r = go(tp=.05, sl=.05, T=3); assert r.why == 0 and abs(r.gross + 5) < 1e-9   # same bar: the stop first
    O[2] = 900; r = go(tp=.05, sl=.05, T=3); assert r.why == 0 and abs(r.gross + 10) < 1e-9
    NS[2] = True; H[2] = 900; L[3] = 940; r = go(tp=.05, sl=.05, T=3); assert r.x == 3 and r.why == 2   # locked: out at the next open
    NS[2] = False; O[2] = 1000; r = go(tp=.05, sl=.05, T=3); assert r.x == 2 and r.why == 0
    assert abs(r.pct - 100 * (950 * .995 * .9975 / (1000 * 1.005 * 1.0015) - 1)) < 1e-9


if __name__ == "__main__": _check(); print("sim checks pass")
