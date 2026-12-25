"""Reviewer's own three-year paths, day by day, with a real ledger per exchange: two exchanges hold E1 and E2, bills hold B. The lab models the outside share as constant; here it is not.
Plans, vols and the dense history come from round 22 (mix22.data). Fails, crashes, top-ups, weekends and forced closing are written fresh."""
import numpy as np, pandas as pd
import tested as V
M = V.M; SIX = V.SIX; CASHR = .04
R, R2, T, D = M.data(); X = D[SIX].to_numpy(np.float32); X = X - X.mean(0); T = T.loc[SIX]
PLAN, VOL, YRS, DRAG = (T[c].to_numpy(float) for c in ("plan", "vol", "years", "x2"))
PLC = np.array([M.PL[n] for n in SIX]); CR = PLC == "cr"; LOST = np.array([M.CRASH[n] if M.PL[n] == "cr" else 0. for n in SIX]); GR = M.G[SIX].to_numpy(float)
P0 = D.index.get_loc(pd.Timestamp("2020-02-20")); FAR = 10 ** 6


def paths(acc, out, seed, N=3000, days=1095, bill=.04, fail=.015, crash=.1, deep=1., edge=1., cost2=False, mm=.03, trig=.75, skew=0., every=1, fix=0.):
    """skew: how unevenly a crash loss lands on the two exchanges. every: months between top-ups. fix: fixed cost of one transfer as a share of the starting account. mm: an exchange closes the positions when its money is under mm of the positions there."""
    cap, fc, _ = V.ACC[acc]; w, m = M.alloc(R, 2027, SIX, cap, fc); w = w[SIX].to_numpy(); mv = m.to_dict(); rng = np.random.default_rng(seed); n = len(X)
    C = np.where(PLC[:, None] == PLC, .8, .3); np.fill_diagonal(C, 1.); c0 = np.where(CR, 0, CASHR); mu = (c0 + (PLAN - c0) * edge) - (DRAG if cost2 else 0)
    mu = mu + rng.standard_normal((N, 6)) @ np.linalg.cholesky(C).T * VOL / np.sqrt(YRS + 2)
    i = rng.integers(0, n, N); j = i.copy(); stress = np.zeros(N, int); tot = np.ones(N); pk = tot.copy(); worst = np.zeros(N); emerg = np.zeros(N); liq = np.zeros(N, bool); due = np.full(N, FAR); q = np.full((N, 2), .5)
    for d in range(days):
        if d % 365 == 0:                                                 # January: money back to its places, a lost exchange replaced
            c = {p: mv[p] * tot for p in M.PLACES}; idle = tot * (1 - sum(mv.values())); pos = w * tot[:, None]; E = np.repeat((c["cr"] * (1 - out) / 2)[:, None], 2, 1); B = c["cr"] * out; ref = E.sum(1); due[:] = FAR; q[:] = .5
        elif d % 30 == 0:                                                # month: even out inside a place, top the exchanges up to the split
            cc = E.sum(1) + B; want = w[CR] / mv["cr"] * cc[:, None]; cc = cc - V.FEE["cr"] * abs(want - pos[:, CR]).sum(1); pos[:, CR] = want
            for p in ("id", "us"):
                k = PLC == p; t = pos[:, k].sum(1); want = w[k] / mv[p] * t[:, None]; pos[:, k] = want * (1 - V.FEE[p] * abs(want - pos[:, k]).sum(1) / np.maximum(t, 1e-9))[:, None]
            q[:] = .5
            if out > 0 and (d // 30) % every: E = np.repeat(((cc - B) / 2)[:, None], 2, 1)                # no transfer this month: fees come out of the exchange money
            else: cc = cc - (.001 * abs(cc * (1 - out) - E.sum(1)) + fix) * (out > 0); E = np.repeat((cc * (1 - out) / 2)[:, None], 2, 1); B = cc * out; ref = E.sum(1); due[:] = FAR
        new = rng.random(N) < 1 / 42; i = np.where(new, rng.integers(0, n, N), (i + 1) % n); hit = rng.random(N) < crash / 365; js = hit & (rng.random(N) < .5)
        j = np.where(js, P0, np.where(stress > 0, (j + 1) % n, i)); stress = np.where(js, 41, np.maximum(stress - 1, 0))
        r = np.where(CR, X[i], X[j]) + mu / 365; r = np.where(hit[:, None] & CR, -LOST * deep, r); no = (pos * GR)[:, CR].sum(1)[:, None] * q
        g = pos * r; pos = pos + g; gc = g[:, CR].sum(1); sh = np.where(hit[:, None] & (q.min(1) > 0)[:, None], np.array([.5 + skew / 2, .5 - skew / 2]), q); E = E + gc[:, None] * sh; B = B * (1 + bill / 365)
        bad = (E < mm * no) & (no > 1e-6); u = rng.random((N, 2)); f = u < 1 - (1 - fail) ** (1 / 365)
        liq |= bad.any(1); z = bad | f; E = np.where(z, 0, E); keep = np.where(z, 0, q).sum(1); pos[:, CR] *= keep[:, None]; q = np.where(z, 0, q) / np.maximum(keep, 1e-9)[:, None]
        t = (E.sum(1) < trig * ref) & (B > .01) & (due == FAR); emerg += t; due = np.where(t, d + 1 + 2 * (d % 7 >= 4), due); go = due <= d
        if go.any(): e = E.sum(1); mvm = np.clip((e + B) * (1 - out) - e, 0, B) * go; B = B - mvm - fix * go; E = E + (mvm * .999 / 2)[:, None]; ref = np.where(go, E.sum(1), ref); due = np.where(go, FAR, due)
        tot = idle + E.sum(1) + B + pos[:, ~CR].sum(1); pk = np.maximum(pk, tot); worst = np.maximum(worst, 1 - tot / pk)
    g = 100 * (np.maximum(tot, 0) ** (365 / days) - 1); return dict(plan=np.percentile(g, 50), bad=100 * np.percentile(worst, 95), half=100 * (worst >= .5).mean(), emerg=emerg.mean() / 3, liq=100 * liq.mean(), mlog=100 * np.log(np.maximum(tot, .01)).mean() / 3)


if __name__ == "__main__":
    print("plan", dict(zip(SIX, PLAN.round(3))), "crash", dict(zip(SIX, LOST)), "days", len(X)); S = (101, 102, 103, 104, 105)
    cases = {"base": {}, "no fail": dict(fail=0), "fail 4%": dict(fail=.04), "half edge": dict(edge=.5), "2x costs": dict(cost2=True), "bills 2%": dict(bill=.02), "bills 0, no fail": dict(bill=0, fail=0), "crash 1.5x deep": dict(deep=1.5), "crash uneven 60/40": dict(skew=.2), "crash uneven 70/30": dict(skew=.4), "$10 a transfer, $50,000": dict(fix=.0002), "$25 a transfer, $50,000": dict(fix=.0005), "$25, $50,000, top-up each quarter": dict(fix=.0005, every=3), "$25, $100,000": dict(fix=.00025)}
    for acc, o in (("steady", .5), ("aggressive", .2), ("aggressive", .3)):
        for k, kw in cases.items():
            if o == .3 and not k.startswith(("base", "crash")): continue
            z = [(paths(acc, 0, s, **kw), paths(acc, o, s, **kw)) for s in (S if k == "base" else S[:2])]; a, b = (pd.DataFrame([q[t] for q in z]) for t in (0, 1)); g = b.plan - a.plan; am, bm = a.mean(), b.mean()
            print(f"{acc} {o} {k}: plan {am.plan:.2f}->{bm.plan:.2f} gain {g.mean():.2f} ({g.min():.2f}..{g.max():.2f}) bad {am.bad:.1f}->{bm.bad:.1f} half {am.half:.2f}->{bm.half:.2f} closed {am.liq:.1f}->{bm.liq:.1f}% emerg/yr {bm.emerg:.2f} meanlog {bm.mlog - am.mlog:+.2f}", flush=True)
