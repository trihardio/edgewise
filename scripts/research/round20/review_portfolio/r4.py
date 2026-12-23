"""Own forward paths, 3 years. Stock books are drawn jointly from 2016-26, crypto books jointly from November 2023 on (both exist), so the two are independent unless a crisis is forced."""
from base import *
R = panel(); H = dict(flow2=.75, lean=.5, vote=.5, nthree=.5, engineA=.6, filing=.5); SAY = dict(lean=.20)
LOSS = dict(flow2=.27, lean=.28); ST, CR = SIX[2:], SIX[:2]; h = R.loc[:END]
T = h[SIX].notna().sum() / 365; m_all = h[SIX].mean() * 365; m5 = h.loc["2022":, SIX].mean() * 365; vol = h.loc["2022":, SIX].rolling(5).sum().std() * 73 ** .5; se = h[SIX].rolling(5).sum().std() * 73 ** .5 / T ** .5


def plan(lo=None, h_=H, second=None):
    lo = np.minimum(m_all, m5) if lo is None else lo; p = pd.DataFrame(dict(a=.04 + (lo - .04) * T / (T + 2) * pd.Series(h_), b=(m_all if second is None else second) - 1.75 * se, c=pd.Series(SAY))); return p.min(axis=1)[SIX]


best = {b: h[b].groupby(h.index.year).sum().loc[lambda s: s.index >= 2022].idxmax() for b in SIX}
ex = pd.Series({b: h[b][h.index.year != best[b]].mean() * 365 for b in SIX})
PL = dict(lab=plan(), strict=plan(second=np.minimum(m_all, m5)), no_best_year=np.minimum(plan(), plan(lo=np.minimum(ex, np.minimum(m_all, m5)), second=ex)), tested=m_all)
PL["bayes"] = np.minimum(plan(), .04 + (np.minimum(m_all, m5) - .04) / vol * T / (T + 4) * vol * .7); PL["half"] = .04 + (PL["lab"] - .04) / 2; PL["flow_dead"] = PL["lab"].where(PL["lab"].index != "flow2", 0.)
print("plan, % a year\n", (100 * pd.DataFrame(PL)).round(1).to_string(), "\nbest year since 2022", best)


def blocks(rng, n, N, D, L):
    new = rng.random((N, D)) < 1 / L; new[:, 0] = True; s = rng.integers(0, n, (N, D)); last = np.maximum.accumulate(np.where(new, np.arange(D), -1), axis=1)
    return (np.take_along_axis(s, last, 1) + np.arange(D) - last) % n


def paths(w, m, mu, N=8000, D=1095, L=21, crash=.1, joint=0., fail=.015, rho=.3, twins=False, hit_size=1., seed=5, start="2016-01-01"):
    """joint: chance that a crypto crash day also starts 40 days of the stock books' own 20 February to 31 March 2020. twins: books of one place share 80% of the error in their mean."""
    rng = np.random.default_rng(seed); s0 = R.loc[start:END, ST].fillna(0); c0 = R.loc["2023-11-02":END, CR]; si, ci = blocks(rng, len(s0), N, D, L), blocks(rng, len(c0), N, D, L); hit = rng.random((N, D)) < crash / 365
    if joint:
        p0 = s0.index.get_loc(pd.Timestamp("2020-02-20"))
        for i, d in zip(*np.nonzero(hit & (rng.random((N, D)) < joint))): k = min(41, D - d); si[i, d:d + k] = p0 + np.arange(k)
    b = list(w.index); pl = np.array([PLACE[x] for x in b]); C = np.full((len(b),) * 2, rho); C[pl[:, None] == pl] = .8 if twins else rho; np.fill_diagonal(C, 1.); sd = (vol / np.sqrt(T + 2))[b].to_numpy(); M = mu[b].to_numpy() + (rng.standard_normal((N, len(b))) @ np.linalg.cholesky(C).T) * sd
    out = rng.random((N, 2)) < 1 - (1 - fail) ** (D / 365); when = np.where(out, rng.integers(0, D, (N, 2)), D + 9); val = np.ones(N); V = np.empty((N, D), np.float32); day = {}
    for p in P3:
        o = np.nonzero(pl == p)[0]
        if not len(o): continue
        src, ix = (c0, ci) if p == "cr" else (s0, si); u = (w.to_numpy()[o] / m[p]); x = src[[b[k] for k in o]]; x = ((x - x.mean()).to_numpy() @ u).astype(np.float32)
        r = x[ix] + (M[:, o] @ u / 365)[:, None].astype(np.float32)
        if p == "cr": r[hit] = -min(1., hit_size * sum(LOSS[b[k]] * u[j] for j, k in enumerate(o)))
        day[p] = np.maximum(r, -1)
    for y in range(D // 365):
        s = slice(365 * y, 365 * y + 365); tot = np.full((N, 365), 1 - m.sum())
        for p, r in day.items():
            e = m[p] * np.cumprod(1 + r[:, s], 1)
            if p == "cr":
                for k in (0, 1): e *= np.where((when[:, k] // 365 == y)[:, None] & (np.arange(s.start, s.stop) >= when[:, k][:, None]), .5, 1.)
            tot += e
        V[:, s] = val[:, None] * tot; val = V[:, s.stop - 1].astype(float)
    fall = (1 - V / np.maximum(np.maximum.accumulate(V, 1), 1)).max(1); g = np.maximum(val, 1e-9) ** (365 / D) - 1; q = lambda v, a: 100 * np.percentile(v, a)
    return dict(yr=q(g, 50), lo=q(g, 5), hi=q(g, 95), fall=q(fall, 50), bad=q(fall, 95), half=100 * (fall >= .5).mean(), start=100 * (V.min(1) <= .5).mean(), down=100 * (val < 1).mean())


if __name__ == "__main__":
    f = lambda d: f"{d['yr']:5.1f} ({d['lo']:.0f} to {d['hi']:.0f}) fall {d['fall']:.0f}/{d['bad']:.0f} half {d['half']:.2f} start {d['start']:.2f} down {d['down']:.0f}"
    CASES = {"lab's assumptions": {}, "no crash day": dict(crash=0), "crash every 5 years": dict(crash=.2), "crash with March 2020 every time": dict(joint=1.), "one mean error per place": dict(twins=True), "blocks of 63 days": dict(L=63),
             "CORRECTED": dict(joint=.5, twins=True, L=42), "CORRECTED, crash every 5 years": dict(joint=.5, twins=True, L=42, crash=.2), "CORRECTED, 5 years": dict(joint=.5, twins=True, L=42, D=1825, N=5000)}
    for a, (menu, cap, size) in ACC.items():
        w, m = weights(R, "2027-01-01", menu, cap, size); print(f"\n{a}: crash day costs the account {100 * sum(w[b] * LOSS[b] for b in CR):.1f}%")
        for c, k in CASES.items(): print(f"  {c:34s} {f(paths(w, m, PL['lab'], **k))}")
        for c in ("strict", "bayes", "no_best_year", "half", "flow_dead", "tested"): print(f"  CORRECTED, plan {c:18s} {f(paths(w, m, PL[c], joint=.5, twins=True, L=42))}")
        print("  CORRECTED, other seeds", [f(paths(w, m, PL['lab'], joint=.5, twins=True, L=42, seed=k)) for k in (1, 2)])
    menu, cap, _ = ACC["moonshot"]
    for size in (1.5, 1.75, 2., 2.25, 2.5): w, m = weights(R, "2027-01-01", menu, cap, size); print(f"moonshot crypto {size}x CORRECTED {f(paths(w, m, PL['lab'], joint=.5, twins=True, L=42))}")
