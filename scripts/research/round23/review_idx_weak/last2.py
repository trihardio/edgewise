"""Claim 2: equal risk, sub-periods, concentration, what the averaging itself is worth."""
from recov import *
LB = RR / "round23/idx_weak"; off = len(z["days"]) - T; g = lambda n: np.asarray(np.load(LB / f"data/{n}.npy", mmap_mode="r")[off:], "float64")
wm = np.load(W / "data/rec_w.npy").astype(float); w0 = voter((40, 250, "ihsg", 10, "A", 0.)); a, o, ot = account(wm), account(w0, hold=True, cap=1.), account(w0, cap=1.); la, lo = account(g("rec_mean")), account(g("rec_aw"), cap=1.); show("lab all v lab as written", la, lo); show("mine all v mine", a, ot)
for n, k in (("2013-21", slice("2013", "2021")), ("2022-26", slice("2022", None)), ("2017-26", slice("2017", None))):
    for m, r in (("all", a), ("held", o), ("topped", ot), ("lab all", la), ("lab rule", lo)): s = st(r[k]); x = (r - bil.reindex(r.index))[k]; print(n, m, np.round(s, 2), "over bills", round(x.mean() / x.std() * 242 ** .5, 2))
for m, r in (("all", a), ("held", o)): q = r["2013":]; print(m, "without 2025", np.round(st(q[q.index.year != 2025]), 2), "worst day", round(100 * q.min(), 1), q.idxmin().date(), "green days/weeks/months", [round(100 * float((((1 + q).resample(f).prod() - 1) > 0).mean())) for f in ("B", "W", "ME")])
x = a - bil.reindex(a.index); y = o - bil.reindex(o.index); k = y["2013":].std() / x["2013":].std(); s = (bil + k * x["2013":]); print("all 128 geared to the old rule's swing", round(k, 2), np.round(st(s), 2), "old", np.round(st(o["2013":]), 2))
R = fr(C).pct_change(fill_method=None).fillna(0).to_numpy(); P = pd.Series((np.vstack([wm[:2] * 0, wm[:-2]]) * R)[d >= "2013"].sum(0), names).sort_values(ascending=False); print("sum of contributions %", round(100 * P.sum(), 1), "best ten", (100 * P.head(10)).round(1).to_dict()); q = wm.copy(); q[:, [names.index(c) for c in P.index[:10]]] = 0; show("without the best ten names", account(q)); q = w0.copy(); P0 = pd.Series((np.vstack([w0[:2] * 0, w0[:-2]]) * R)[d >= "2013"].sum(0), names).sort_values(ascending=False); q[:, [names.index(c) for c in P0.index[:10]]] = 0; show("rule as written without its ten", account(q, hold=True, cap=1.))
rng = np.random.default_rng(3); M = {v: voter(v) for v in VER}; Q = []
for _ in range(15): r = account(sum(deal(M[v], rng) for v in VER) / 128); u = (r - bil.reindex(r.index))["2013":]; Q.append((st(r["2013":])[0], u.mean() / u.std() * 242 ** .5))
Q = np.array(Q); print("random stocks: a year", Q[:, 0].mean().round(1), Q[:, 0].max().round(1), "Sharpe over bills mean", Q[:, 1].mean().round(2), "best", Q[:, 1].max().round(2))
S = [];
for v in VER: r = account(M[v], hold=True, cap=1.); u = (r - bil.reindex(r.index))["2013":]; S.append((st(r["2013":])[0], u.mean() / u.std() * 242 ** .5, st(r["2013":])[2]))
print("single versions, mean a year / Sharpe over bills / fall", np.mean(S, 0).round(2), "all in one", round(float(x["2013":].mean() / x["2013":].std() * 242 ** .5), 2))
