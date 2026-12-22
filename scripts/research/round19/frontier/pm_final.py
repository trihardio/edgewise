"""Final read of the NO book: real-book costs, yearly choice, luck, stress, daily file."""
import itertools, numpy as np, pandas as pd, pm_roll as R
from pm_real import pay
M = {c: R.cell(*c) for c in itertools.product(R.BAND, R.HZ, R.KIND, R.MC)}; M = {c: z.assign(base=pay(z)) for c, z in M.items()}; rng = np.random.default_rng(0)
def chain(rank=0):
    out = []
    for y in (2025, 2026):
        cut = pd.Timestamp(f"{y}-01-01").timestamp(); sc = {c: R.score(z, cut) for c, z in M.items()}; c = sorted(sc, key=sc.get)[::-1][rank]; z = M[c]; out.append(z[(z.ts >= cut) & (z.ts < cut + 365 * 86400)])
    return pd.concat(out)
Z = chain(); q = R.roi(Z); g = q.groupby(Z.ev).mean(); print("bets", len(Z), "events", len(g), "a bet", round(g.mean() * 100, 2), "t", round(g.mean() / g.std() * len(g) ** .5, 2), "NO won", round(1 - Z.win.mean(), 3), "paid", round(Z.base.mean(), 3))
s, u = R.account(Z); r = R.rep(s, "yearly choice, real book", u); r.rename("ret").rename_axis("date").round(6).to_csv("returns_polymarket_no.csv")
for x in (.01, .02, .03): R.rep(R.account(Z, x)[0], f"  another {x * 100:.0f}c worse")
for k in range(1, 10): s2, u2 = R.account(chain(k)); R.rep(s2, f"  choice number {k + 1}", u2)
p = Z["last"].to_numpy(); eq = []
for _ in range(500): z = Z.copy(); z["win"] = (rng.random(len(z)) < p).astype(int); eq.append(R.account(z)[0].iloc[-1])
print("if last prices were fair: median", round(np.median(eq) - 1, 3), "at or above ours", np.mean(np.array(eq) >= s.iloc[-1]))
m = r.resample("ME").apply(lambda x: (1 + x).prod() - 1); print("months up", round((m > 0).mean(), 2), "worst", round(m.min(), 3), "best", round(m.max(), 3)); t = q.groupby(Z.ev).sum().sort_values(); print("without best 10 events: a bet", round(g.drop(t.index[-10:]).mean() * 100, 2), "%")
full = [R.score(z, 9e18) for z in M.values()]; print("menu", len(full), "share with t above 0:", np.mean(np.array(full) > 0).round(2), "| $5,000+ cells:", np.mean([R.score(z, 9e18) > 0 for c, z in M.items() if c[3] == 5000]).round(2))
