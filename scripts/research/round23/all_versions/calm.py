"""Calm in Bulls: best 5 of 120 versions each January (live) against all, positions summed in one account.
Each version is a stream of 28 daily tranches; here every version owns 1/V of the account's money at each renewal (a tranche renewed on day i gets
equity/(28 V)), so no pot is refilled for free: a renewal trades the difference and pays for it, orders of versions that renew the same day net out."""
import sys, time, itertools
from common import *
import os; os.chdir(ROOT); sys.path.insert(0, "scripts/research/round21/review_calm_coins")
import sim
m = sim.M("all"); T, Nc = len(m.idx), len(m.cols); GRID = sim.GRID
V0 = pd.read_parquet(sim.R + "V_all.parquet"); name = lambda v: "/".join(map(str, v))
print("coins", Nc, "days", m.idx[0].date(), m.idx[-1].date(), "versions", len(GRID))
PK = {}


def book(choice, cm=1.0, sl=.005, a=None, net=True, detail=False):
    """choice(year) -> versions. Lots: (tranche, stop) by coin, with average entry. Tranche k renews on days i with (i - t0) % 28 == k."""
    a = a or m.t0; stops = (0., .5); U = np.zeros((28, 2, Nc)); AV = np.zeros((28, 2, Nc)); E, eq = 1., np.ones(T); prev = None; cost = m.cost * cm
    trade = orders = 0.
    for i in range(a, T):
        px = m.O[i].copy(); bad = np.isnan(px); px[bad] = np.nan_to_num(m.Cf[i - 1][bad])
        if prev is not None: E += float((U.sum((0, 1)) * (px - prev))[~np.isnan(prev)].sum())      # last close to this open
        vs = choice(m.idx[i].year); k = (i - a) % 28; tg = np.zeros((2, Nc)); w = E / 28 / len(vs)
        for v in vs:
            if not m.gate(i, v[1], v[4]): continue
            key = (i, v[0], v[1], v[2])
            if key not in PK: PK[key] = m.picks(i, *key[1:])
            L, S = PK[key]
            if len(L) and len(S): j = stops.index(v[3]); tg[j, L] += w * .5 / len(L); tg[j, S] -= w * .5 / len(S)
        with np.errstate(all="ignore"): nu = np.where(tg != 0, tg / px, 0.)
        old = U[k]; d = nu - old; o = np.abs(d.sum(0)) * px if net else np.abs(d).sum(0) * px; E -= float((o * cost).sum()); trade += o.sum() / E; orders += (o > 1e-9).sum()
        with np.errstate(all="ignore"):
            grow = np.where(old * nu <= 0, px, np.where(np.abs(nu) > np.abs(old), (old * AV[k] + (nu - old) * px) / nu, AV[k])); AV[k] = np.where(nu != 0, grow, 0)
        U[k] = nu
        p, h, tot = m.Cf[i], m.H[i], U.sum((0, 1)); E -= float((tot * m.F[i] * px).sum())
        line = AV[:, 1] * 1.5; hit = (U[:, 1] < 0) & (h[None] >= line)
        pnl = np.where(tot != 0, tot * (np.nan_to_num(p) - px), 0).sum()
        if hit.any():
            t, c = np.nonzero(hit); f = np.maximum(px[c], line[t, c]) * (1 + sl); u = U[t, 1, c]
            pnl += (u * (f - p[c])).sum(); E -= (np.abs(u) * f * cost[c]).sum(); U[t, 1, c] = 0
        E += float(pnl); dead = (i >= m.lastbar) & (i < T - 1); x = U[:, :, dead]
        if np.abs(x).sum() > 0: E -= float((np.abs(x).sum((0, 1)) * p[dead] * cost[dead]).sum()); U[:, :, dead] = 0
        eq[i] = E; prev = p
        assert E > 0
    r = pd.Series(np.r_[0, eq[1:] / eq[:-1] - 1], m.idx)[a:]
    return (r, trade / ((T - a) / 365), orders / (T - a)) if detail else r


def yearly(k, V=V0):
    P = {}
    for y in range(2020, 2027):
        p = V[V.index.year < max(y, 2022)]; P[y] = [GRID[V.columns.get_loc(c)] for c in (p.mean() / p.std()).fillna(-9).nlargest(k).index]
    return P


if __name__ == "__main__":
    out = {}; C = lambda r: r[r.index.year >= 2022]
    # own check: one version, one tranche set, against the reviewer's 28-start mean
    v = GRID[V0.columns.get_loc("90/100/0.4/0.5/bull")]; mine = book(lambda y: [v]); q = np.mean([m.sub(*v, m.t0 + s) / 1 for s in range(28)], 0); his = pd.Series(np.r_[0, q[1:] / q[:-1] - 1], m.idx)[m.t0:]
    show("check: 90/100/0.4/0.5/bull mine", C(mine)); show("check: his 28 pots", C(his)); print("corr", round(mine.corr(his), 4), flush=True)
    def do(nm, ch, k):
        a, tr, od = book(ch, detail=True); b = book(ch, cm=2.0); out[nm] = C(a); go("calm_in_bulls", nm + f" [{od:.0f} orders a day, turns {tr:.0f}]", k, C(a), C(b)); return C(a)
    for k in (5, 1, 20): P = yearly(k); globals()[f"b{k}"] = do(f"best {k} each January" + (" (live)" if k == 5 else ""), lambda y: P[y], k)
    pool = {"all 120": GRID, "bull gate (24)": [g for g in GRID if g[4] == "bull"], "bull gate, stop (12)": [g for g in GRID if g[4] == "bull" and g[3]], "bull or broad (48)": [g for g in GRID if g[4] in ("bull", "broad")],
            "bull or broad, stop (24)": [g for g in GRID if g[4] in ("bull", "broad") and g[3]], "bull, stop, top 100, short 40% (3)": [g for g in GRID if g[4] == "bull" and g[3] and g[1] == 100 and g[2] == .4],
            "bull, stop, wildness 30 and 180 (8)": [g for g in GRID if g[4] == "bull" and g[3] and g[0] != 90], "gate always (24)": [g for g in GRID if g[4] == "always"]}
    for nm, g in pool.items(): r = do(nm, lambda y: g, len(g)); print("   minus live, t:", diff_t(r, b5), flush=True)
    pd.DataFrame(out).to_parquet(H / "data/calm.parquet")
