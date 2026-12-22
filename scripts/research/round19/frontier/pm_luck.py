"""Luck checks for the rolling NO book: same markets and days, side drawn by coin, 300 times; without the best theme and best month; daily returns file."""
import itertools, numpy as np, pandas as pd, pm_roll as R
M = {c: R.cell(*c) for c in itertools.product(R.BAND, R.HZ, R.KIND, R.MC)}; parts = []
for y in (2025, 2026):
    cut = pd.Timestamp(f"{y}-01-01").timestamp(); sc = {c: R.score(z, cut) for c, z in M.items()}; c = max(sc, key=sc.get); z = M[c]; parts.append(z[(z.ts >= cut) & (z.ts < cut + 365 * 86400)]); print(y, c)
Z = pd.concat(parts); s, u = R.account(Z); q = R.rep(s, "rolling NO book", u); q.rename("ret").rename_axis("date").round(6).to_csv("returns_polymarket_no.csv")
Z["roi"] = R.roi(Z); py = Z.yes_px.fillna(Z["last"] + .03).clip(.03, .97); fy = Z.fee.map(R.FEE).fillna(R.OLD) * py * (1 - py); ry = (Z.win - py - fy) / (py + fy); rng = np.random.default_rng(0); real = Z.roi.groupby(Z.ev).mean().mean(); print("mean a bet, by event: NO", round(real * 100, 2), "% | YES", round(ry.groupby(Z.ev).mean().mean() * 100, 2), "%")
sim = [pd.Series(np.where(rng.random(len(Z)) < .5, Z.roi, ry), Z.index).groupby(Z.ev).mean().mean() for _ in range(300)]; print("coin side: mean", round(np.mean(sim) * 100, 2), "best", round(max(sim) * 100, 2), "beat us", np.mean(np.array(sim) >= real))
# same prices, answers redrawn as if prices were fair (last trade = true chance)
p = Z["last"].to_numpy(); eq = []
for _ in range(300):
    z = Z.copy(); z["win"] = (rng.random(len(z)) < p).astype(int); e, _u = R.account(z); eq.append(e.iloc[-1] - 1)
print("if prices were fair: account return median", f"{np.median(eq):.1%}", "95th", f"{np.percentile(eq, 95):.1%}", "share at or above ours", np.mean(np.array(eq) >= s.iloc[-1] - 1))
m = q.resample("ME").apply(lambda x: (1 + x).prod() - 1); print("months up", (m > 0).mean().round(2), "worst", m.min().round(3), "best", m.max().round(3), "without best 2 months a year", round(((1 + m.sort_values()[:-2]).prod() ** (12 / (len(m) - 2)) - 1) * 100, 1))
g = (Z.roi).groupby(Z.ev).sum(); print("top events", [(Z[Z.ev == k].evt.iloc[0][:40], round(v, 1)) for k, v in g.nlargest(3).items()], "bottom", [(Z[Z.ev == k].evt.iloc[0][:40], round(v, 1)) for k, v in g.nsmallest(4).items()])
for st in (.01, .03): s2, u2 = R.account(Z, 0., st); R.rep(s2, f"stake {st}", u2)
