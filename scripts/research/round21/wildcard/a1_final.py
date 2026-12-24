"""Pump Echo: no choice of setting at all (ten settings, a tenth each), fee doubled, account sizes, and the live state of the rule."""
from gas5 import *
import gas_book as G
US = load("KXAAAGASD"); X = {"KXAAAGASD": US, "KXDIESELD": load("KXDIESELD")}; C = G.candidates(US, X); idx = pd.date_range("2026-07-01", "2026-12-23")
def avg(C, eq=5000.): return pd.concat([G.run(v[v.d >= "2026-07-01"], eq)[0].reindex(idx).fillna(0) for v in C.values()], axis=1).mean(axis=1)
def tell(n, s): mo = (1 + s).groupby(s.index.month).prod() - 1; print(f"{n:36s}", {k: float(v) for k, v in G.stats_(s, idx).items()}, "months", mo.mul(100).round(1).to_dict(), "without best", round(100 * ((1 + mo.drop(mo.idxmax())).prod() - 1), 1))
b, pick = G.chain(C); s, t = G.run(b); tell("chain", s); s.reindex(idx).fillna(0).rename("ret").rename_axis("date").to_csv(D / "returns_pump_echo.csv"); a = avg(C); tell("ten settings, a tenth each", a); a.rename("ret").rename_axis("date").to_csv(D / "returns_pump_echo_average.csv")
f2 = b.copy(); f2["c"] = f2.c + np.minimum(fee(f2.c), .02); tell("chain, fee twice", G.run(f2)[0])
CC = {k: v.assign(c=v.c + .01 + np.minimum(fee(v.c), .02)) for k, v in C.items()}; tell("chain, fee twice and 1c worse", G.run(G.chain(CC)[0])[0]); tell("average, fee twice and 1c worse", avg(CC))
for nm in ("KXAAAGASD", "KXDIESELD"): tell("average, only " + nm, avg({k: v[v.s == nm] for k, v in C.items()}))
for e in (1000, 5000, 20000, 50000): tell(f"chain on ${e}", G.run(b, e)[0]); tell(f"average on ${e}", avg(C, e))
w = t[t.n > 0]; print("contract cost", w.c.mean().round(2), "avg win c", round(100 * (w.pay - w.c)[w.pay > 0].mean(), 1), "avg loss c", round(100 * (w.pay - w.c)[w.pay == 0].mean(), 1), "return on stake", round(100 * w.pl.sum() / (w.n * w.c).sum(), 1), "% ; R", round(((w.pay - w.c) / w.c).mean(), 3)); z = prep(US, 3); print("weights today (3 h): logit = a*quote + b*move*4m(1-m) + c:", logit.fit(z[["pm", "z1"]], z.yes).round(3))
