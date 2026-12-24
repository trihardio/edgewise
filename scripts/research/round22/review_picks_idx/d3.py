"""The account when the forms were not hand-picked: all 44 mixes of the lab's own list (11 score sets x 4 cuts), 704 versions, same January choice. Then: gate and hold fixed, number kept, luck, market share of the return, best trades."""
from d1 import *
A = Acc(); T, N = A.T, A.N; KS = {"six": range(6), "n+v+ret": (0, 1, 2), "n+v+ret+up": (0, 1, 2, 5), "n+v": (0, 1), "learned four": (2, 3, 4, 5), "ret+rank": (2, 4), "n": (0,), "ret": (2,), "top": (3,), "rank": (4,), "up": (5,)}
wide = {f"{k} {c}": (v, c) for k, v in KS.items() for c in (.9, .95, .975, None)}
for tag in ("lab", "123"):
    S, liq = scores(tag); R = grid(A, S, liq, forms=wide); R.to_parquet(D / f"wide_{tag}.parquet"); out, p = chain(R); show(f"{tag}: 704 versions, best 15", out, A.days); F(dict(date=A.days, ret=out))[A.yr >= 2016].to_csv(D / f"wide_{tag}.csv", index=False)
    from collections import Counter; print("   chosen forms", Counter(x.split("|")[0] for v in p.values() for x in v).most_common(6), "gate", Counter(x.split("|")[3] for v in p.values() for x in v), "hold", Counter(x.split("|")[2] for v in p.values() for x in v))
    show("   2x costs, same choices", chain(grid(A, S, liq, forms=wide, cx=2.), R, cost=.032)[0], A.days)
    for k in (1, 5, 50, 704): show(f"   {k} kept", chain(R, top=k)[0], A.days)
    for g in ("0.0", "0.4"): c = [x for x in R if x.endswith("|" + g)]; show(f"   gate {g} only", chain(R[c])[0], A.days)
    if tag == "lab": B = pd.read_parquet(D / "d1_lab.parquet"); [show(f"   lab's 128, gate {g} only", chain(B[[x for x in B if x.endswith('|' + g)]])[0], A.days) for g in ("0.0", "0.4")]; mine = chain(B)[0]
S, liq = scores("lab"); A.pool = liq & A.tr; od = A.order(form(S, liq & A.tr, range(6), .95), 3); o, ex, lg = fast(A, od, 20, .4, a=A.days.searchsorted(pd.Timestamp("2016-01-04")), log=True); show("shipped form, 20 sessions, gate", o, A.days); print("   trades", len(lg), "win", round(100 * (lg[:, 3] > 0).mean(), 1), "mean", round(100 * lg[:, 3].mean(), 2), "exposure", round(ex[A.yr >= 2016].mean(), 2)); g = np.sort(lg[:, 5])[::-1]; print("   gain of the best 10 and 25 trades as a share of all", round(g[:10].sum() / g.sum(), 2), round(g[:25].sum() / g.sum(), 2))
C = np.load(D / "base.npz")["Cl"]; r = np.zeros((T, N), "float32"); r[1:] = C[1:] / C[:-1] - 1; w = liq & A.tr; ew = np.zeros(T); ew[1:] = [np.nanmean(np.clip(r[t][w[t - 1]], -.5, 1)) for t in range(1, T)]; q = A.yr >= 2016
for n, b in (("average liquid stock", ew), ("the same, only while the gate is open", np.where(np.r_[0, A.br[:-1]] > .4, ew, 0))): show(n, b, A.days); c = np.cov(mine[q], b[q]); beta = c[0, 1] / c[1, 1]; e = mine[q] - beta * b[q]; print("   account beta", round(beta, 2), "corr", round(np.corrcoef(mine[q], b[q])[0, 1], 2), "left over a year", round(100 * e.mean() * 243, 1), "t", round(e.mean() / e.std() * q.sum() ** .5, 1))
rng = np.random.default_rng(3); st = calm(liq) >= .8; Z = []
for k in range(60):
    s = np.repeat(rng.random((T // 20 + 1, N)), 20, 0)[:T]; o = fast(A, A.order(np.where(st, s, np.nan), 3), 20 + 20 * (k % 2), .4, a=A.days.searchsorted(pd.Timestamp("2016-01-04")))[0]; x = stat(o, A.days); Z.append((x["cagr"], x["sh"]))
Z = np.array(Z); print("random strong names, same gate and holds: mean", Z.mean(0).round(2), "best of 60", Z.max(0))
