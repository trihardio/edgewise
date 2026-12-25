"""The alarm on all six books at once, in round 22's planned paths: every book may die on a random day (chance a year 0, 10, 20, 30%), a dead book earns minus its costs. Same random days for all rules.
A stopped book runs on on paper; its money goes to the books still held, by the portfolio's own weights for that subset; every move of money costs 0.15% coins, 0.5% Jakarta, 0.2% US.
Checked against round 22's own simulator first. added = points of planned growth at the bad-case fall of 'never stop'."""
from c import *; import rules as Q, contextlib, io, itertools
sys.path.insert(0, str(RS / "round22/portfolio")); import mix22 as M
R, R2 = (pd.read_parquet(RS / f"round22/portfolio/data/{k}.parquet") for k in ("R", "R2")); N6 = M.N6; T = M.plan(R); X2 = (np.log1p(R.loc[:M.END, N6]).mean() - np.log1p(R2.loc[:M.END, N6]).mean()) * 365; Dn = M.dense(R, N6); t = T.loc[N6]; pl = M.PL[N6].to_numpy(); cr = pl == "cr"; CO = np.where(cr, .0015, np.where(pl == "id", .005, .002)); CR = np.array([M.CRASH.get(n, 0.) for n in N6])
NP, DAYS = 4000, 1095; FEE = X2.clip(lower=.005).to_numpy(); PLAN = t["plan"].to_numpy(); VOL = Dn.std().to_numpy()
def weights(fc):
    W = np.zeros((64, 6)); C = np.zeros((64,))
    for k in range(1, 64):
        mn = [n for j, n in enumerate(N6) if k >> j & 1]; w, m = M.alloc(R, 2027, mn, M.C40, fc); W[k, [N6.index(n) for n in w.index]] = w.to_numpy(); C[k] = m["cr"]
    return W, C
def world(rate, seed, revive=0., together=0.):
    """daily returns of every book on paper [path, day, book], whether it lives, crash days, days on which an exchange takes half of the coin money"""
    g = np.random.default_rng(seed); x = Dn.to_numpy(np.float32); x = x - x.mean(0); n = len(x); new = g.random((NP, DAYS)) < 1 / 42; new[:, 0] = True; s = g.integers(0, n, (NP, DAYS)); at = np.maximum.accumulate(np.where(new, np.arange(DAYS), 0), 1); i = (np.take_along_axis(s, at, 1) + np.arange(DAYS) - at) % n; hit = g.random((NP, DAYS)) < .1 / 365
    C = np.where(pl[:, None] == pl, .8, .3); np.fill_diagonal(C, 1.); mm = PLAN + (g.standard_normal((NP, 6)) @ np.linalg.cholesky(C).T) * (t["vol"] / np.sqrt(t["years"] + 2)).to_numpy(); e = g.exponential(1, (NP, 6)); e2 = g.exponential(1, (NP, 6)); both = g.random((NP, 1)) < together; e = np.where(both & cr, e[:, :1], e)
    die = e * 365 / rate if rate else np.full((NP, 6), 1e9); back = die + (e2 * 365 / revive if revive else 1e9); d = np.arange(DAYS)[None, :, None]; al = (d < die[:, None]) | (d >= back[:, None]); out = np.where(g.random((NP, 2)) < 1 - .985 ** 3, g.integers(0, DAYS, (NP, 2)), DAYS + 1)
    j = i.copy(); p0 = Dn.index.get_loc(pd.Timestamp('2020-02-20'))
    for a, q in zip(*np.nonzero(hit & (g.random((NP, DAYS)) < .5))): k = min(41, DAYS - q); j[a, q:q + k] = p0 + np.arange(k)          # half of the coin crash days start February 2020 in the stock books
    r = np.where(cr, x[i], x[j]) + np.where(al, mm[:, None] / 365, -FEE / 365).astype(np.float32); return r, al, hit, out, die
def account(on, wd, W, fc):
    r, al, hit, out, die = wd; k = (on * (1 << np.arange(6))).sum(2); w = W[k]; coins = w @ cr; g = (np.where(hit[:, :, None] & cr, -CR, r) * w).sum(2)
    tr = np.zeros(g.shape); tr[:, 1:] = (np.abs(w[:, 1:] - w[:, :-1]) * CO).sum(2); f = np.zeros(g.shape)
    for j in (0, 1): a = np.flatnonzero(out[:, j] < DAYS); f[a, out[a, j]] += .5 * np.minimum(coins[a, out[a, j]] / fc, .5)
    e = np.cumprod(1 + np.maximum(g - tr - f, -.95), 1); pk = np.maximum(np.maximum.accumulate(e, 1), 1); return round(float(100 * (np.median(e[:, -1]) ** (1 / 3) - 1)), 2), round(float(np.percentile(100 * (1 - e / pk).max(1), 95)), 1), round(100 * float((~on & al).mean()), 1), round(100 * float((on & ~al).sum() / max((~al).sum(), 1)), 1)
def alarm(f, wd, own=None, only=None, **k):
    r = wd[0]; on = np.ones(r.shape, bool)
    for j in range(6):
        if only is not None and j not in only: continue
        kk = dict(k) if own is None else dict(k, out=own[j], back=own[j] * .75); on[:, :, j] = f(r[:, :, j], PLAN[j] / 365, -FEE[j] / 365, **kk)
    return on
def stoprule(wd):
    """the paper accounts' rule today: 1.25 x the tested worst fall, for good"""
    r = wd[0]; on = np.ones(r.shape, bool)
    for j, n in enumerate(N6): e = np.cumprod(1 + r[:, :, j], 1); d = 1 - e / np.maximum(np.maximum.accumulate(e, 1), 1); y = (1 + R[n].dropna()).cumprod(); h = max(.15, 1.25 * float((1 - y / y.cummax()).max())); on[:, 1:, j] = ~np.maximum.accumulate(d > h, 1)[:, :-1]
    return on
def add(a, b): return round(((a[0] - 4) / a[1] / ((b[0] - 4) / b[1]) - 1) * (b[0] - 4), 2)
if __name__ == "__main__":
    print(pd.DataFrame(dict(plan=PLAN, cost=FEE, swing=VOL * 365 ** .5, sharpe=PLAN / VOL / 365 ** .5), N6).round(3).to_string()); w, m = M.alloc(R, 2027, N6, M.C40, 2.)
    f = [M.forward(Dn, T, w, m, N=4000, seed=s) for s in (7, 8)]; WW = {fc: weights(fc) for fc in (1., 2.)}; wd = world(0., 7); print("round 22's simulator", np.mean([q["yr"] for q in f]), np.mean([q["dd_bad"] for q in f]), "| this one", account(np.ones(wd[0].shape, bool), wd, WW[2.][0], 2.)[:2], flush=True)
    b = dict(die=.2, revive=.1); RULES = {"never": None, "knows it at once": "oracle", "stop rule of today": "halt", "fall 1.0": (Q.fall, dict(k=1.)), "fall 1.5": (Q.fall, dict(k=1.5)), "fall 2.0": (Q.fall, dict(k=2.)), "last 180 days < -0.5": (Q.roll, dict(L=180, out=-.5, back=.25)), "last 180 days < -1": (Q.roll, dict(L=180, out=-1., back=0.)), "last 365 days < 0": (Q.roll, dict(L=365, out=0., back=.5)), "last 730 days < 0": (Q.roll, dict(L=730, out=0., back=.5)), "costs > all, 365 days": (Q.ratio, dict(L=365, x=1.)), "cusum 2": (Q.cusum, dict(h=2., hb=1.5)), **{f"chance {o}": (Q.bayes, dict(out=o, back=round(o * .75, 3), **b)) for o in (.25, .35, .45, .55, .65, .75)}, "chance 0.55, Flow only": (Q.bayes, dict(out=.55, back=.41, only=[0], **b)), "chance 0.55, coins only": (Q.bayes, dict(out=.55, back=.41, only=[0, 1], **b)), "three levels": (Q.level3, dict(die=.2, out=.45))}; rows = []
    for rate in (0., .1, .2, .3):
        for sd in (7, 8, 9):
            wd = world(rate, sd); base = {}
            for nm, q in RULES.items():
                on = np.ones(wd[0].shape, bool) if q is None else wd[1].copy() if q == "oracle" else stoprule(wd) if q == "halt" else alarm(q[0], wd, **q[1])
                for fc in (1., 2.):
                    a = account(on, wd, WW[fc][0], fc); base.setdefault(fc, a); rows.append([nm, rate, fc, sd, *a, add(a, base[fc])])
            print(rate, sd, flush=True); del wd
    d = pd.DataFrame(rows, columns=["rule", "rate", "fc", "seed", "plan", "bad", "living_out", "dead_held", "added"]); d.to_csv(D / "s4.csv", index=False); a = d.groupby(["fc", "rule", "rate"], sort=False)[["plan", "bad", "living_out", "dead_held", "added"]].mean()
    for fc in (1., 2.): print("coins at", fc); print(a.loc[fc].unstack("rate")[["added", "plan", "bad"]].round(1).to_string()); print(a.loc[fc].unstack("rate")[["living_out", "dead_held"]].round(0).to_string()) if fc == 2 else None
    log([["s4 account", f"{i}", round(v, 2), "points added"] for i, v in a.added.items()])
