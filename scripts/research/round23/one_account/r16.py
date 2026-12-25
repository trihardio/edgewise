"""16. The rule handed in: hold on the exchanges only what the coin positions need, the rest of the coin money in Treasury bills. Same positions as today. Steady (coins 1x): half outside. Aggressive (2x): a fifth outside. Five fresh seeds (41 to 45), all seven cases; then the real days with the bill rate of each day (FRED DTB3), at 1x and 2x costs, every start day of the year in steps of 12. Writes the returns files."""
import numpy as np, pandas as pd
import sim
from sim import *
from r10 import CASE
from r11 import go, fred
import r11
from r5 import M
ACC = {"steady": (1., W27, M.C35, (.25, .5)), "aggressive": (2., W27, M.C40, (.1, .2, .3))}; N = 3000; o = []
if __name__ == "__main__":
    R1, R2 = pd.read_parquet(DT / "R1.parquet")[B6], pd.read_parquet(DT / "R2.parquet")[B6]; k = (R1.mean() - R2.mean()).to_numpy() * 365
    for s in range(41, 46):
        for c, a in CASE.items():
            sim.DEEP = DEEP * a.get("deep", 1.); e = a.get("edge"); e = 1. - (np.random.default_rng(100 + s).random((N, 6)) < .25) if isinstance(e, str) else e; X, hit, out, _ = paths(s, N, edge=e, crash=a.get("crash", .1), fail=a.get("fail", .015)); X -= (k / 365 if a.get("drag") else 0 * k).astype(np.float32)
            for n, (f, w, _, st) in ACC.items():
                for z in (0., *st): W, p = run(X, w, L(f), hit, out, fees=2. if a.get("drag") else 1., stash=z); o.append(dict(account=n, outside=z, seed=s, case=c, **score(W)))
    d = pd.DataFrame(o); d.to_csv(H / "data/r16.csv", index=False)
    for m in ("yr", "bad", "half"): print(m); print(d.pivot_table(index=["account", "outside"], columns="case", values=m, sort=False).round(2).to_string())
    for n in ACC: u = d[(d.case == "plan") & (d.account == n)]; q = u.pivot(index="seed", columns="outside", values="yr"); print(n, "gain a year, least / mean / most of five seeds", {z: q[z].sub(q[0.]).agg(["min", "mean", "max"]).round(2).tolist() for z in q if z})
    for n, (f, w, cap, st) in ACC.items():
        z = {"steady": .5, "aggressive": .2}[n]; b, a, b2, a2 = (go(c, f, v, 0., lambda: {}, cap=cap)[0] for c, v in ((1, 0.), (1, z), (2, 0.), (2, z))); a.rename("ret").rename_axis("date").to_csv(H / f"returns_{n}_bills_outside.csv", float_format="%.8f"); b.rename("ret").rename_axis("date").to_csv(H / f"returns_{n}_now.csv", float_format="%.8f")
        y = ((1 + a).groupby(a.index.year).prod() - (1 + b).groupby(b.index.year).prod()) * 100; print(n, "now", M.summ(b), "\n   with", M.summ(a), "\n   2x costs now, with", M.summ(b2)["yr"], M.summ(a2)["yr"], "| gain", round(36500 * (a - b).mean(), 2), M.boot(a - b), "by year", y.round(2).to_dict(), "\n  ", M.colours(a))
