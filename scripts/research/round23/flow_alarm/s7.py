"""Where does the money of a stopped book go, and at which chance should each book go? Same paths as s4.
Money: 'spread' = the portfolio's own weights for the books left; 'bills' = the others keep their size, the stopped book's money earns the bill rate; 'half' = the middle of the two."""
from s4 import *
WS = {fc: weights(fc)[0] for fc in (1., 2.)}; BILL = M.CASH / 365
def mixw(W, fc, how):
    full = W[63]; B = np.array([full * [(k >> j) & 1 for j in range(6)] for k in range(64)]); return W if how == "spread" else B if how == "bills" else (W + B) / 2
FREE = np.array([1., 1., 1., 1., 1., 1.])
def acc(on, wd, W, fc, idle):
    """account() with interest on what a stopped book leaves idle against the full account (its own money, not the borrowed part)"""
    r, al, hit, out, die = wd; k = (on * (1 << np.arange(6))).sum(2); w = W[k]; u = np.where(cr, 1 / fc, 1.); left = np.maximum((W[63] * u).sum() - w @ u, 0) if idle else 0.; coins = w @ cr; g = (np.where(hit[:, :, None] & cr, -CR, r) * w).sum(2) + left * BILL; tr = np.zeros(g.shape); tr[:, 1:] = (np.abs(w[:, 1:] - w[:, :-1]) * CO).sum(2); f = np.zeros(g.shape)
    for j in (0, 1): a = np.flatnonzero(out[:, j] < DAYS); f[a, out[a, j]] += .5 * np.minimum(coins[a, out[a, j]] / fc, .5)
    e = np.cumprod(1 + np.maximum(g - tr - f, -.95), 1); pk = np.maximum(np.maximum.accumulate(e, 1), 1); return round(float(100 * (np.median(e[:, -1]) ** (1 / 3) - 1)), 2), round(float(np.percentile(100 * (1 - e / pk).max(1), 95)), 1), round(100 * float((~on & al).mean()), 1), round(100 * float((on & ~al).sum() / max((~al).sum(), 1)), 1)
if __name__ == "__main__":
    wd = world(0., 7); one = np.ones(wd[0].shape, bool); print("each book: points at the same fall when it is dead and held, or stopped (spread / bills), against six living books"); BE = {}
    for fc in (1., 2.):
        b = acc(one, wd, WS[fc], fc, False)
        for j, n in enumerate(N6):
            q = (wd[0].copy(), *wd[1:]); g0 = q[0][:, :, j].mean(0).mean(); q[0][:, :, j] += -FEE[j] / 365 - PLAN[j] / 365; h = add(acc(one, q, WS[fc], fc, False), b); on = one.copy(); on[:, :, j] = False; s = add(acc(on, wd, WS[fc], fc, False), b); c = add(acc(on, wd, mixw(WS[fc], fc, "bills"), fc, True), b); BE[fc, j] = (s / h, c / h); print(f"coins {fc:.0f}x {n:10s} dead and held {h:+.1f}, stopped: spread {s:+.1f}, bills {c:+.1f} | stop when the chance of death is over {max(s, 0) and 0 or s / h:.2f} (spread) {c / h:.2f} (bills)", flush=True)
            del q
    del wd; b = dict(die=.2, revive=.1); lim = lambda fc, m: [float(np.clip(BE[fc, j][m], .15, .9)) for j in range(6)]; best = [float(np.clip(np.mean([BE[1., j][1], BE[2., j][1]]), .15, .9)) for j in range(6)]
    RULES = {"never": None, "knows it at once": "oracle", "stop rule of today": "halt", "fall 0.75": (Q.fall, dict(k=.75)), "fall 1.0": (Q.fall, dict(k=1.)), "fall 1.0, no return": (Q.fall, dict(k=1., back=-1.)), "fall 1.25": (Q.fall, dict(k=1.25)), "fall 1.5": (Q.fall, dict(k=1.5)), **{f"chance {o}": (Q.bayes, dict(out=o, back=round(o * .75, 3), **b)) for o in (.35, .45, .55, .65)}, "chance, line per book": (Q.bayes, dict(own=best, **b)), "chance 0.55, Flow only": (Q.bayes, dict(out=.55, back=.41, only=[0], **b)), "fall 1.0, Flow only": (Q.fall, dict(k=1., only=[0])), "fall 1.0, coins only": (Q.fall, dict(k=1., only=[0, 1]))}; rows = []
    for rate in (0., .1, .2, .3):
        for sd in (7, 8, 9):
            wd = world(rate, sd); base = {}
            for nm, q in RULES.items():
                on = np.ones(wd[0].shape, bool) if q is None else wd[1].copy() if q == "oracle" else stoprule(wd) if q == "halt" else alarm(q[0], wd, **q[1])
                for fc in (1., 2.):
                    if nm == "never": base[fc] = acc(on, wd, WS[fc], fc, False)
                    for how in ("spread", "half", "bills"): a = acc(on, wd, mixw(WS[fc], fc, how), fc, how != "spread"); rows.append([nm, how, rate, fc, sd, *a, add(a, base[fc])])
            print(rate, sd, flush=True); del wd
    d = pd.DataFrame(rows, columns=["rule", "money", "rate", "fc", "seed", "plan", "bad", "living_out", "dead_held", "added"]); d.to_csv(D / "s7.csv", index=False); a = d.groupby(["fc", "rule", "money", "rate"], sort=False)[["plan", "bad", "living_out", "dead_held", "added"]].mean(); s = d.groupby(["fc", "rule", "money", "rate"], sort=False).added.agg(lambda v: v.max() - v.min()); print("spread between seeds, middle and most", s.median().round(2), s.max().round(2))
    for fc in (1., 2.): x = a.loc[fc].added.unstack(["money", "rate"]).round(1); print("coins at", fc, "points at the same fall"); print(x.to_string())
    print(a.loc[2.].xs("bills", level="money")[["plan", "bad", "living_out", "dead_held"]].unstack("rate").round(1).to_string()); log([["s7 account", f"{i}", round(v, 2), "points added"] for i, v in a.added.items()])
