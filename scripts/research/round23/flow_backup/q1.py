"""December 2026 of the Backup Book's parts, and both-crowds lean: rolling returns file, luck check at one band, since the break of Binance's ratio in July 2025."""
from b3 import *
P9 = [k for k in A_ if k not in ("trend", "mlbook")]; W = scale(build(P9), .15, 1.5); a = V.account(W, .0005)["2026-12-01":]; print("nine parts, 15% swings, 1 December to", a.index[-1].date(), f"{100*((1+a).prod()-1):+.1f}% (Winner Picker and the 42-fact machine have no positions after 30 November)"); print({k: round(100 * float((1 + ret[k]["2026-12-01":].fillna(0)).prod() - 1), 1) for k in P9})
OLD, NEW = y["live: B+G and G on OKX"].astype(float), y["same, both crowds for B"].astype(float); r = {}
for nm, w in (("old", OLD), ("both", NEW)):
    for c in (1., 2.): r[nm, c] = V.roll_band(V.ban(w, bad), cost=c)[0]
r["both", 1.].rename("ret").rename_axis("date").to_csv(ME / "returns_lean_two_both_crowds.csv"); (ME / "returns_lean_two_bybit_crowd.csv").unlink(missing_ok=True)
x = r["both", 1.]; line("both crowds, rolling band", x, r["both", 2.]); line("live form, rolling band", r["old", 1.], r["old", 2.]); print("green", *(round(100 * float((((1 + x).resample(f).prod() - 1) > 0).mean())) for f in ("D", "W", "ME")), "worst day", round(100 * x.min(), 1), "without best year", round(st(x[x.index.year != 2026])["cagr"], 1), "days", len(x))
g = lambda s0: pd.concat([(lambda p, q: p * q.std() / p.std() - q)(V.account(V.ban(NEW, bad), b)[s0:], V.account(V.ban(OLD, bad), b)[s0:]) for b in V.BANDS], axis=1).mean(axis=1)
for s0 in ("2023-11", "2024-07", "2025-07"): e = g(s0); print("one band for both, gain at equal swings from", s0, round(e.mean() * 36500, 1), "t", round(tst(e), 1))
