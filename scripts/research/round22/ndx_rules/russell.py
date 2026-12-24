"""Russell ranks forecast from the rank day: value order of US companies, 1,000th place with a band of 2.5% of total value either side; who moves from the 1000 to the 2000 (bought by small-company funds), the other way (sold), and who enters the 2000 from below. Excess over IWM."""
from panel import *
import duckdb
RD = "2011-05-31 2012-05-31 2013-05-31 2014-05-30 2015-05-29 2016-05-27 2017-05-12 2018-05-11 2019-05-10 2020-05-08 2021-05-07 2022-05-06 2023-04-28 2024-04-30 2025-04-30 2026-04-30".split(); EF = "2011-06-24 2012-06-22 2013-06-28 2014-06-27 2015-06-26 2016-06-24 2017-06-23 2018-06-22 2019-06-28 2020-06-26 2021-06-25 2022-06-24 2023-06-23 2024-06-28 2025-06-27 2026-06-26".split()
m2 = np.load(D / "mc2.npz"); MJ, MB = m2["J"], m2["B"]; YS = z["YS"].astype(str); ads = {l.split("|")[0] for f in ("nasdaqlisted.txt", "otherlisted.txt") for l in open(D / f, encoding="utf-8") if "Depositary" in l or " L.P" in l or "Limited Partnership" in l}; foreign = np.isin(YS, list(ads)); w5 = etf("IWM"); big = None; small = None; rows = []; ctl = []
def ex(j, a, b):
    """close a-1 to close b-1, less IWM; a dead company keeps its last value"""
    r = np.nan_to_num(np.asarray(R[a:b, j], "f8")); return np.prod(1 + np.clip(r, -.99, 3)) - np.prod(1 + w5[0][a:b])
for rd, ef in zip(RD, EF):
    s, e = ix(rd, "right") - 1, ix(ef, "right") - 1; v = np.array(MC[s], "f8"); v[MJ] = np.where(np.isfinite(v[MJ]), v[MJ], MB[s]); px = np.asarray(P[s], "f8"); ok = (np.asarray(DV20[s], "f8") * 252 > .1 * np.where(v > 3e9, v, 0)) & np.isfinite(v) & np.isfinite(px) & (px >= 1) & ~foreign & (v > 3e7) & (np.asarray(DV20[s], "f8") > 2e5) & (LAST >= s); i = np.flatnonzero(ok); i = i[np.argsort(-v[i])][:3000]; c = np.cumsum(v[i]) / v[i].sum(); rk = np.full(N, 9999); rk[i] = np.arange(len(i)); cut = c[min(999, len(i) - 1)]; lo, hi = 850, 1220; B = rk < 1000
    if big is not None: B = np.where(big, rk < hi, rk < lo); down = big & ~B & (rk < 3000); up = small & B; new = ~big & ~small & ~B & (rk < 2600) & (np.asarray(P[max(s - 250, 0)], "f8") > 0)
    if big is not None:
        for tag, g in (("1000 to 2000", down), ("2000 to 1000", up), ("into 2000 from below", new)):
            J = np.flatnonzero(g & (LAST >= s + 2)); md = s + 1 + (e - s) // 2; rows += [(rd[:4], tag, YS[j], float(np.asarray(DV20[s, j])), ex(j, s + 2, md + 1), ex(j, md + 1, e - 4), ex(j, e - 4, e + 1), ex(j, e + 1, min(e + 11, T)), ex(j, s + 2, e + 1)) for j in J]
        y1 = np.nansum(np.log1p(np.clip(np.nan_to_num(np.asarray(R[s - 250:s + 1], "f4")), -.99, 3)), 0); pool = np.flatnonzero(small & ~B & (rk >= 1220) & (rk < 2000) & (LAST >= s + 2))      # same one-year return, not crossing the line
        for j in np.flatnonzero(up & (LAST >= s + 2)): near = pool[np.argsort(np.abs(y1[pool] - y1[j]))[:5]]; ctl.append((rd[:4], y1[j], ex(j, s + 2, e + 1), np.mean([ex(q, s + 2, e + 1) for q in near])))
    big, small = B, (rk < 3000) & ~B
f = pd.DataFrame(rows, columns="y tag t dv first_half second_half last_week after_10 all".split()); f.to_parquet(D / "russell.parquet"); print(f.groupby(["tag", "y"]).size().unstack().to_string())
for tag, g in f.groupby("tag"):
    for a, b in (("2012", "2018"), ("2019", "2026")):
        h = g[g.y.between(a, b)]; m = h.groupby("y")[["first_half", "second_half", "last_week", "after_10", "all"]].mean(); print(tag, a, b, " | ".join(f"{k} {100*m[k].mean():+.1f}% t{m[k].mean()/m[k].std()*len(m)**.5:.1f}" for k in m))
c = pd.DataFrame(ctl, columns="y y1 up same".split()); c["d"] = c.up - c.same; m = c.groupby("y")[["up", "same", "d"]].mean(); print("CONTROL", (100 * m).round(1).T.to_string()); print(" | ".join(f"{k} {100*m[k].mean():+.1f}% t{m[k].mean()/m[k].std()*len(m)**.5:.1f}" for k in m))
