"""Crowd Clock, Auction Clock, Discount Snapback: turnover, cost a year, and what a wider band (or a higher bar for a swap) and cheaper fills change. Weights and forecasts of the reviewers' rebuilds."""
import sys, os, pathlib, warnings, importlib.util; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
import numpy as np, pandas as pd
MY = pathlib.Path(__file__).resolve().parent; RS = MY.parents[1]; ntr = 0; out = {}
def mod(n, p): s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
def st(r, rf): e = np.cumprod(1 + r); n = len(r) / 252; x = r - rf; return 100 * (e[-1] ** (1 / n) - 1), x.mean() / x.std() * 252 ** .5, 100 * (1 - e / np.maximum.accumulate(np.maximum(e, 1))).max()
def acct(Tg, R, rf, band, edge, fee, bor):
    """Tg: target weights for the day (T x k), R: returns that day; units drift, traded back when off by band"""
    w = np.zeros(Tg.shape[1]); o = np.zeros(len(R)); tu = 0.
    for t in range(len(R)):
        q = Tg[t]; off = q - w; go = (np.abs(off) > band) | ((q == 0) & (w != 0)); n = np.where(go, np.where(q != 0, q - np.sign(off) * edge * band, 0), w); x = np.abs(n - w).sum(); tu += x; g = n @ R[t] + (1 - n.sum()) * rf[t] - np.maximum(n.sum() - 1, 0) * bor / 252 - np.maximum(-n, 0).sum() * bor / 252 - fee * x; o[t] = g; w = n * (1 + R[t]) / (1 + g)
    return o, tu / len(R) * 252
def table(nm, Tg, R, rf, m, bor, bands, fee=.0005):
    global ntr; b0 = None
    for b, e in bands:
        (o, tu), (o2, _) = acct(Tg[m], R[m], rf[m], b, e, fee, bor), acct(Tg[m], R[m], rf[m], b, e, 2 * fee, bor); z, z2 = st(o, rf[m]), st(o2, rf[m]); b0 = o if b0 is None else b0; d = o - b0; ntr += 1; out[f"{nm} b{b} e{e:.0f}"] = o
        print(f"{nm} band {b:.2f} edge {e:.0f}: {z[0]:5.1f}% xSh {z[1]:.2f} DD {z[2]:4.1f} t/o {tu:5.1f} cost {100 * tu * fee:.2f} | 2x {z2[0]:5.1f}% | v first {25200 * d.mean():+.2f} t {d.mean() / (d.std() + 1e-12) * len(d) ** .5:.1f}", flush=True)
B = ((.02, 0.), (.05, 0.), (.1, 0.), (.2, 0.), (.05, 1.), (.1, 1.), (.2, 1.), (.3, 1.))
c = mod("crowd_rb", RS / "round21/review_etf_flows/rebuild.py"); fl, oo, dt, rf, ix = c.setup(); fl = fl[["index", "ndx", "spx"]]; V, Wt, Q, q, s, N_ = c.build(fl, oo, dt, rf, ix, top=115); m = ix.year >= 2011; print("Crowd Clock: versions", V.shape[1], "lab form", [round(x, 2) for x in st(c.book(q, s, oo, dt, rf)[m], (rf.to_numpy() * dt)[m])], "mean exposure", round((q + s)[m].mean(), 2)); table("Crowd", np.c_[q, s], np.nan_to_num(oo[["QQQ", "SPY"]].to_numpy()), rf.to_numpy() * dt, m, .005, B); del V, Q, Wt
cwd = os.getcwd(); a = mod("auc_rb", RS / "round21/review_calendar_money/rebuild.py"); p, r, idx, cal, au = a.load(); f_ = a.rf_daily(idx); S = a.signals(cal, au); n = len(idx); R, F = r.values, f_.values; V = a.ver_ret(S[:n], R, F); P = a.pick(V, f_, idx); w = a.target(S, P, idx); m = idx.year >= 2008; os.chdir(cwd)
x, t = a.account(w[m], R[m], F[m]); print("Auction Clock: reviewer's account", a.stats(pd.Series(x, idx[m]), f_[m])["cagr"]); table("Auction", w[:, None], R[:, None], F, m, .005, B)
sys.path.insert(0, str(RS / "round19/review_wildcard")); from sim import *
d = load(); z = pd.read_pickle(H / "data/pred.pkl"); r_ = z["r"]; mix = z["P"]["mix"]; h, l, lc = np.log(d["high"]), np.log(d["low"]), np.log(d["close"]); eta = (h + l) / 2; s2 = (4 * (lc - eta) * (lc - eta.shift(-1))).shift(1).rolling(250, min_periods=60).mean(); cost = .0005 + np.maximum(np.sqrt(s2.clip(lower=0)), .01 / d["close"]).clip(upper=.02) / 2
seen = np.maximum(cost, .0005 + .00225); auct = cost * 0 + .0005 + .0006; b0 = {}
def dl(nm, x, k):
    global ntr; ntr += 1; x = x["2006":]; b0.setdefault(k, x); g = x - b0[k]; q = stats(x); y = (g.groupby(g.index.year).sum() > 0).sum(); print(f"Discount {nm:46s} {q['cagr']}% Sh {q['sharpe']} DD {q['dd']} | v live {25200 * g.mean():+.1f} t {g.mean() / (g.std() + 1e-12) * len(g) ** .5:.1f} better {y}/21", flush=True); return x
for cn, ch in (("tested spread", cost), ("spread seen (0.45% at least)", seen), ("spread seen, 2x", 2 * seen)):
    for K, lam in ((10, 2), (10, 3), (10, 4), (10, 6), (10, 9), (15, 3), (20, 3)): x = sim(mix, r_, cost, K, lam, charge=ch); n_ = x.attrs["swaps"]; y = dl(f"{cn}: {K} funds, bar {lam}x; {n_ / 24:.0f} swaps a year", x, cn); out[f"disc {cn} {K} {lam}"] = y.to_numpy() if False else 0
for K, lam in ((10, 2), (10, 4)): dl(f"bar on spread seen: {K}, {lam}x", sim(mix, r_, seen, K, lam, charge=seen), "spread seen (0.45% at least)"); dl(f"closing auction 0.11% a side: {K}, {lam}x", sim(mix, r_, cost, K, lam, charge=auct), "tested spread")
with open(MY / "trials.csv", "a") as f_: f_.write(f"other,{ntr},\"Crowd Clock, Auction Clock, Discount Snapback: bands, swap bar, fills\"\n")
