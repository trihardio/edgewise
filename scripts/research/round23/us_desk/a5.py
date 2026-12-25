"""Session Reports (accepted 09:00 to 15:30, bought at that close, sold at the next close or opening) alone and in the account. -> data/a5.npz"""
import acct; from rdlib import *
Rn = np.load(H.parents[1] / "round22/review_us_dead/data/Rs_new.npy", mmap_mode="r"); e5 = np.load(H / "data/eng5.npz"); acct.EW = e5["Wm"].astype("f8"); E = cand(); d0 = E.e0.values; S = {k: np.nan_to_num(E[k].values) for k in "zsg"}; m = yr >= 2016; d = np.maximum(d0, 0)
okS = ((E.mc >= 5e8) & (E.hsc < .005) & (E.px >= 2) & (E.age < 3) & E.pm & (E.mn < 930) & (E.yr >= 2014)).values & (d0 > 0) & (d0 < T - 1); ws = weights(d, okS, S); k = np.flatnonzero(ws > 0); k = k[np.argsort(d0[k], kind="stable")]; g = np.array([np.nan_to_num(Rn[d0[q] + 1, E.j.values[q]]) for q in k]); hc = E.hsc.values[k]
SS = {c: (d0[k] + 1, ws[k], g - c * (2 * hc + .001), np.ones(len(k))) for c in (0., .5, 1., 2.)}; print("reports", len(k), "sessions", len(np.unique(d0[k])), "mean before costs %.2f%%, cost %.2f%%" % (100 * g.mean(), 100 * (2 * hc + .001).mean()))
for c, a in SS.items(): show(f"Session Reports alone, costs x{c}", TB + np.bincount(a[0], a[1] * a[2], T))
sh = np.random.default_rng(1); z = []
for _ in range(100):
    p = np.arange(len(E)); v = np.flatnonzero(okS); p[v] = v[sh.permutation(len(v))]; w = weights(d, okS, {q: S[q][p] for q in "zsg"}); u = np.flatnonzero(w > 0); r = TB + np.bincount(d0[u] + 1, w[u] * (np.array([Rn[d0[q] + 1, E.j.values[q]] for q in u]) - 2 * E.hsc.values[u] - .001), T); z.append(stats(r)["cagr"])
print("100 shuffled scores: mean %.1f best %.1f" % (np.mean(z), np.max(z)))
ok = (E.ok & (E.yr >= 2014)).values & (d0 >= 0) & np.isfinite(E.r1.values); w = weights(d, ok, S); RD = {c: rdarr(E, w, opening(E, c)) for c in (1., 2.)}; ALL = list(range(54)); Yh = {Y: (0., 0) if Y < 2016 else (1., 2) if Y < 2020 else (1., 0) if Y == 2026 else (1., 3) for Y in range(2014, 2027)}; MG = dict(small=1., eng=.9, rd=.5, short=.3); out = {}
def go(n, key, sc=1, **kw):
    f = lambda c: {a: (b[c] if a == "rd" else (b[c][0], b[c][1] * sc, b[c][2], b[c][3]) if a == "sess" else b) for a, b in kw.items()}; r, u = run(ALL, 3, hedge=Yh, marg=MG, **f(1.)); r2, _ = run(ALL, 3, hedge=Yh, marg=MG, cost=2., **f(2.)); show(n, r); show("      2x costs", r2); print("      Session money on its days", u["sess"][u["sess"] > 0].mean().round(3), "Engine", u["eng"][m].mean().round(2)); out[key] = r; out[key + "_2x"] = r2; return r
a = go("Filing Drift + Report Day + Engine 0.2", "a", rd=RD, eng=1., engcap=.2); b = go("  + Session Reports x1", "b", rd=RD, eng=1., engcap=.2, sess=SS); diff(b, a); c = go("  + Session Reports x2", "c", sc=2, rd=RD, eng=1., engcap=.2, sess=SS); diff(c, a); np.savez(H / "data/a5.npz", **out)
