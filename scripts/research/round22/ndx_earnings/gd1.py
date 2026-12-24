"""Guidance words (round 20's full-text lists: raised, cut, record) on report days, and whether drift is stronger on crowded days, on Fridays, after a double, or when words and price disagree. Entry at the open after the report session."""
from lab import *
F = pd.read_parquet(D / "feat2.parquet"); F = F[(F.mc >= 1e9) & (F.dv.fillna(2e7) >= 5e6) & (F.p >= 3) & F.prt & (F.y >= 2010)].reset_index(drop=True); t, q = F.rd.values, F.q.values; C = np.array(cabn()); A = np.array(abn()); OC_ = np.array(oc()); t1 = np.minimum(t + 1, T - 1); J = np.load(D / "pan.npz")["J"]; ix = np.full(J.max() + 1, -1); ix[J] = np.arange(N)
on = np.nan_to_num(A[t1, q] - OC_[t1, q])
for h in (5, 21, 63): F[f"n{h}"] = np.where(t + h < T, C[np.minimum(t + h, T - 1) + 1, q] - C[t1, q] - on, np.nan)
F["z0"] = (F.x0 / F.sd.clip(.008)).clip(-8, 8)
for f in ("guideup", "guideup2", "guidecut", "record"):
    e = pd.read_parquet(D.parents[2] / f"round20/us_text/data/e_{f}.parquet"); j = e.j.values; ok = (j < len(ix)); e = e[ok]; e = e[ix[e.j.values] >= 0]; s = set(zip(ix[e.j.values].tolist(), e.k.values.astype(int).tolist())); F[f] = [any((a, b + d) in s for d in (-1, 0, 1)) for a, b in zip(q.tolist(), t.tolist())]
    print(f, len(e), "matched", int(F[f].sum()), F[F[f]].y.value_counts().sort_index().to_dict())
F["up"] = F.guideup | F.guideup2
def row(lab, m):
    o = []
    for y in ("n5", "n21", "n63"):
        for e, x in (("", F[m]), ("L", F[m & (F.y >= 2019)])): b = F[(F.nas == True)][y].mean() * 0; a = tstat(x[y].clip(-.5, .5), t[x.index] // {"n5": 5, "n21": 21, "n63": 63}[y]); o.append("%s%s %+.2f(%.1f)" % (y, e, 100 * a[0], a[1]))
    print(f"{lab:38s} n {int(m.sum()):6d} x0 {100 * F.x0[m].mean():+.1f}", " ".join(o), flush=True)
big = F.mc >= 2e9
for un, u in (("nas", F.nas), ("nyse", ~F.nas)):
    row(un + " all", u); row(un + " raised", u & F.up); row(un + " raised, up 5%+", u & F.up & (F.x0 > .05)); row(un + " raised, down 3%+", u & F.up & (F.x0 < -.03)); row(un + " no raise, up 5%+", u & ~F.up & (F.x0 > .05)); row(un + " cut", u & F.guidecut); row(un + " cut, up", u & F.guidecut & (F.x0 > .01)); row(un + " cut, down 5%+", u & F.guidecut & (F.x0 < -.05)); row(un + " record, up 5%+", u & F.record & (F.x0 > .05)); row(un + " record, down 3%+", u & F.record & (F.x0 < -.03))
    hi = F.z0 > 2; lo = F.z0 < -2; c = np.expm1(F.crowd); fr = pd.Series(pd.to_datetime(days[t]).dayofweek.values)
    for lab, m in (("up big", hi), ("down big", lo)):
        for l2, m2 in (("crowded 100+", c >= 100), ("quiet < 25", c < 25), ("second big up in a row", F.L1 > 2), ("last one down big", F.L1 < -2), ("third big up", (F.L1 > 1) & (F.L2 > 1)), ("Friday", fr == 4), ("at 52w high", F.hi < .15), ("far below high", F.hi > 1.5)): row(f"{un} {lab}, {l2}", u & big & m & m2)
