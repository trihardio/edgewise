"""Keep the Report Day names a few sessions longer (no extra trade, a small IWM short against them), and Session Reports kept 1 to 5 sessions; alone (stream) and in the account. Selection: cuts .95 and .98, half-spread under 0.3%. -> data/a7.npz"""
import acct; from rdlib import *
Rn = np.load(H.parents[1] / "round22/review_us_dead/data/Rs_new.npy", mmap_mode="r"); e5 = np.load(H / "data/eng5.npz"); acct.EW = e5["Wm"].astype("f8"); E = cand(); d0 = E.e0.values; d = np.maximum(d0, 0); S = {k: np.nan_to_num(E[k].values) for k in "zsg"}; m = yr >= 2016; CU = (.95, .98); HM = .003; hs = E.hsc.values; J = E.j.values
ok = (E.ok & (E.yr >= 2014)).values & (d0 >= 0) & np.isfinite(E.r1.values) & (hs < HM); w = weights(d, ok, S, cuts=CU); okS = ((E.mc >= 5e8) & (hs < HM) & (E.px >= 2) & (E.age < 3) & E.pm & (E.mn < 930) & (E.yr >= 2014)).values & (d0 > 0) & (d0 < T - 1); ws = weights(d, okS, S, cuts=CU)
HB = .015 / 252
def ext(w, first, last, hedged, half, c=1., both=False):
    """one row a name and session it is still held: day, weight, return over the short; the last session pays nothing extra for Report Day (its sale is already charged), Session Reports pay the round trip on their first day"""
    k = np.flatnonzero(w > 0); o = []
    for a in range(first, last + 1):
        u = k[d0[k] + a < T]; t = d0[u] + a; r = np.nan_to_num(np.array([Rn[x, y] for x, y in zip(t, J[u])], "f8")); o.append(np.c_[t, w[u] * half, r - (IWM[t] + HB if hedged else 0) - (c * (2 * hs[u] + .001) if both and a == first else 0) - (.0002 * c if hedged and a == first else 0)])
    o = np.concatenate(o); o = o[np.argsort(o[:, 0], kind="stable")]; return o[:, 0].astype(int), o[:, 1], o[:, 2], np.ones(len(o))
def st(a): return TB + np.bincount(a[0], a[1] * (a[2] - TB[a[0]]), T)
rd = {c: rdarr(E, w, opening(E, c)) for c in (1., 2.)}; b0 = TB + np.bincount(rd[1.][0], rd[1.][1] * rd[1.][2], T); show("Report Day (cuts .95 .98, half-spread < 30 bps)", b0)
for H_ in (1, 2, 3, 5, 10): r = b0 + st(ext(w, 1, H_, True, 1.)) - TB; show(f"  names kept {H_} more sessions, hedged", r); print("      the extra sessions alone:", {k: round(float(v), 2) for k, v in stats(st(ext(w, 1, H_, True, 1.))).items() if k in ("cagr", "sx", "dd")}, "unhedged", {k: round(float(v), 2) for k, v in stats(st(ext(w, 1, H_, False, 1.))).items() if k in ("cagr", "sx", "dd")})
for H_ in (1, 2, 3, 5, 10): show(f"Session Reports kept {H_}, hedged", st(ext(ws, 1, H_, True, 1., both=True)))
def join(*A): A = [np.array(a) for a in A]; q = np.concatenate(A, 1); q = q[:, np.argsort(q[0], kind="stable")]; return q[0].astype(int), q[1], q[2], q[3]
ALL = list(range(54)); Yh = {Y: (0., 0) if Y < 2016 else (1., 2) if Y < 2020 else (1., 0) if Y == 2026 else (1., 3) for Y in range(2014, 2027)}; MG = dict(small=1., eng=.9, rd=.5, short=.3); out = {}
def go(n, key, **kw):
    f = lambda c: {a: (b[c] if isinstance(b, dict) else b) for a, b in kw.items()}; r, u = run(ALL, 3, hedge=Yh, marg=MG, **f(1.)); r2, _ = run(ALL, 3, hedge=Yh, marg=MG, cost=2., **f(2.)); show(n, r); show("      2x costs", r2); print("      kept over night", u["sess"][m].mean().round(3), "Engine", u["eng"][m].mean().round(2)); out[key] = r; out[key + "_2x"] = r2; return r
a = go("Filing Drift + Report Day", "a", rd=rd); e = go("Filing Drift + Report Day + Engine 0.15", "ae", rd=rd, eng=1., engcap=.15)
for H_ in (1, 3, 5): x = {c: ext(w, 1, H_, True, 1., c) for c in (1., 2.)}; b = go(f"  + kept {H_} more", f"k{H_}", rd=rd, sess=x); diff(b, a)
s3 = {c: ext(ws, 1, 3, True, 1., c, True) for c in (1., 2.)}; b = go("  + Session Reports 3", "s3", rd=rd, sess=s3); diff(b, a); x = {c: join(ext(w, 1, 3, True, 1., c), s3[c]) for c in (1., 2.)}; b = go("  + kept 3 + Session Reports 3", "k3s3", rd=rd, sess=x); diff(b, a); b = go("  + kept 3 + Session Reports 3 + Engine 0.15", "k3s3e", rd=rd, sess=x, eng=1., engcap=.15); diff(b, e)
np.savez(H / "data/a7.npz", **out)
