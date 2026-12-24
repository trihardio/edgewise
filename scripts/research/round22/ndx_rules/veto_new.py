"""Do not hold a company in its first year after joining in December: Strongest Few (simple form of lab ndx_rotation) with and without that list, one simulator, against random lists of the same size."""
from data import *
sys.path.insert(0, str(R22 / "ndx_rotation")); import rule
d = pd.to_datetime(days); CL = pd.DataFrame(np.exp(np.cumsum(np.log1p(np.clip(R, -.95, 5)), 0)), d).where(np.isfinite(P).cumsum(0) > 0); Q = pd.Series(np.cumprod(1 + np.nan_to_num(qqq)), d); MS = [m.to_numpy() for m in rule.measures(CL, Q)]; a0 = ix("2011-01-03"); RR = np.nan_to_num(R)
def sim(mask):
    ranks = [np.where(np.isfinite(m) & mask, -m, np.inf) for m in MS]; w = np.zeros((3, 5, K)); W = np.zeros((T, K), "f4")
    for t in range(a0, T):
        w *= 1 + RR[t]; s = w.sum(2, keepdims=True); w = np.divide(w, s, out=np.zeros_like(w), where=s > 0); day = t % 5
        for i, rk in enumerate(ranks):
            o = np.argsort(rk[t], kind="stable")[:9]; o = o[np.isfinite(rk[t][o])]; held = [k for k in o if w[i, day, k] > 0][:3]; new = held + [k for k in o[:6] if k not in held][:3 - len(held)]; w[i, day] = 0; w[i, day, new] = 1 / 3
        x = w.mean((0, 1)); x[x < .03] = 0; W[t] = x / max(x.sum(), 1e-9)
    pos = np.vstack([np.zeros((2, K)), W[:-2]]); r = (pos * RR).sum(1); drift = pos * (1 + RR); drift /= np.maximum(drift.sum(1, keepdims=True), 1e-9); to = np.abs(np.vstack([pos[1:], pos[-1:]]) - drift).sum(1); return r - .0005 * np.r_[0, to[:-1]], W
b = ix("2014-01-01"); n = (T - b) / 252; q = lambda r: (100 * (np.prod(1 + r[b:]) ** (1 / n) - 1), (r[b:] - np.nan_to_num(bil[b:])).mean() / r[b:].std() * 252 ** .5, 100 * (1 - np.cumprod(1 + r[b:]) / np.maximum.accumulate(np.cumprod(1 + r[b:]))).max())
base, W0 = sim(M); print("\nVETO base %.1f%% Sharpe %.2f fall %.0f%%" % q(base)); ev = events(); ev = ev[(ev.side == "add") & (ev.n >= 0) & ~ev.spin]; yb = [np.prod(1 + base[yr == y]) for y in range(2014, 2027)]
for tag, g, H_ in (("December joiners, 125 sessions", ev[ev.kind == "annual"], 125), ("December joiners, 250 sessions", ev[ev.kind == "annual"], 250), ("all joiners, 250 sessions", ev, 250)):
    m = M.copy(); 
    for r in g.itertuples(): m[r.e:r.e + H_, r.n] = False
    x, _ = sim(m); hit = (W0[b:] * (M[b:] & ~m[b:])).sum(1).mean(); print(tag, "%.1f%% Sharpe %.2f fall %.0f%%" % q(x), f"| the book held them {100*hit:.0f}% of its money | by year", " ".join(f"{y}:{100*(np.prod(1+x[yr==y])-u):+.0f}" for y, u in zip(range(2014, 2027), yb)))
    if H_ == 250 and "December" in tag:
        rng = np.random.default_rng(22); z_ = []
        for _ in range(20):
            m2_ = M.copy()
            for e, h in g.groupby("e"): c = rng.choice(np.flatnonzero(M[min(e, T - 1)]), len(h), replace=False); m2_[e:e + H_, c] = False
            z_.append(q(sim(m2_)[0])[:2])
        z_ = np.array(z_); print("   random lists of the same size: %.1f%% (Sharpe %.2f), best %.1f%% (%.2f), share beating it on Sharpe %.2f" % (*z_.mean(0), *z_.max(0), (z_[:, 1] >= q(x)[1]).mean()))
