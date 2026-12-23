"""The same 243 follow forms on three venues that know nothing of each other: Binance, OKX, Gate. Nothing refitted; Gate includes delisted coins.

Members of a month: the 100 most traded Binance perps of the month before. Values of day D (end of day) are traded at 04:00 UTC of D+1 on Binance perps, 0.15% a side, real funding.
"""
import re
import sys

import numpy as np
import pandas as pd

from b1_whale import A as A0
from b1_whale import f, o, q
from b3_whale import A as AB
from ev import D, H
from o2lib import average, facts, frame, members, prices, rk
from stats import ex_best, log, st, yr

lo, hi = pd.Timestamp("2023-11-01"), pd.Timestamp("2026-12-23")
P, R = prices(o, f, "2023-09-01")
mem = members(q, P)
sh = lambda z: z.set_axis(z.index + pd.Timedelta("1D")).reindex(P.index)
base = lambda s: re.sub(r"^1(?:000)+", "", s[:-4])
VEN = {}
B = {k: AB[f"{k}_last"].rename(columns=base) for k in ("ttp", "tta", "ls")}
VEN["binance"] = {k: z.loc[:, ~z.columns.duplicated()].reindex(columns=P.columns) for k, z in B.items()}
G = {p.stem: pd.read_parquet(p) for p in (D / "gate").glob("*.parquet")}
VEN["gate"] = {k: frame({c: x.set_index("t")[n] for c, x in G.items()}, P.columns) for k, n in (("ttp", "top_lsr_size"), ("tta", "top_lsr_account"), ("ls", "lsr_account"))}
K = {p.stem: pd.read_parquet(p) for p in (D / "okx").glob("*.parquet")}
VEN["okx"] = {k: frame({c: x[x.col == k].set_index("t").v for c, x in K.items()}, P.columns) for k in ("ttp", "tta", "ls")}
tt = lambda x: round(float((lambda w: w.mean() / w.std() * len(w) ** .5)((1 + x).resample("W").prod() - 1)), 1)
F, S1 = {}, {}
for v, A in VEN.items():
    F[v] = facts(A, sh, mem)
    a = lo if v != "okx" else pd.Timestamp("2024-04-01")
    s = lambda x: x[(x.index >= a) & (x.index < hi)]
    m, V, W = average(F[v], R, each=True)
    m, V = s(m), s(V)
    T = pd.DataFrame({k: st(V[k]) for k in V}).T
    log(f"venue_{v}", [dict(name=k, **T.loc[k]) for k in T.index])
    S1[v] = m
    print(f"== {v}: coins a day", round(s(F[v]["both1"].notna().sum(axis=1)).mean()), "of", round(s(mem.sum(axis=1)).mean()), "|", st(m), yr(m), "weekly t", tt(m), "| 2x", st(s(average(F[v], R, .003))), "| no best year", ex_best(m),
          "| forms above 0: %.2f" % (T.cagr > 0).mean())
    print("   one more day late", st(s(average(F[v], R, late=1)))["sh"], "|", {x: st(V[[k for k in V if k.startswith(x)]].mean(axis=1))["sh"] for x in ("lean", "size", "both")}, "| before Oct 2025", st(m[m.index < "2025-10-01"]), "after", st(m[m.index >= "2025-10-01"])["cagr"])
    rng = np.random.default_rng(0)
    n = []
    for _ in range(40):
        p = rng.permutation(len(P.columns))
        n.append(st(s(average({"both1": pd.DataFrame(F[v]["both1"].to_numpy()[:, p], P.index, P.columns).where(mem)}, R, 0)))["sh"])
    g = st(s(average({"both1": F[v]["both1"]}, R, 0)))["sh"]
    print("   before costs %.2f, coin names shuffled %.2f sd %.2f, as good %.2f" % (g, np.mean(n), np.std(n), np.mean(np.array(n) >= g)))
Z = pd.DataFrame(S1)
print("daily correlation", Z.corr().round(2).to_dict())
Z.to_parquet(D / "venues.parquet")
MIX = ("binance", "gate")  # the two venues that cover every member; OKX stays a separate witness
C = {k: rk(sum(F[v][k].fillna(0) for v in MIX).where(mem & (sum(F[v][k].notna().astype(int) for v in MIX) == 2))) for k in F["binance"]}
s = lambda x: x[(x.index >= lo) & (x.index < hi)]
c, V, W = average(C, R, each=True)
c, V = s(c), s(V)
log("venue_mix", [dict(name=k, **st(V[k])) for k in V])
print("== Binance and Gate ranks added:", st(c), yr(c), "weekly t", tt(c), "| 2x", st(s(average(C, R, .003))), "| 3x cost", st(s(average(C, R, .0045)))["cagr"], "| no best year", ex_best(c), "| a day late", st(s(average(C, R, late=1))), "| before Oct 2025", st(c[c.index < "2025-10-01"]))
print("quarters", {str(k.date())[2:7]: round(v * 100, 1) for k, v in ((1 + c).resample("QE").prod() - 1).items()})
c.rename("ret").rename_axis("date").to_csv(H / "returns_big_money_lean_venues.csv")
pd.DataFrame(W, P.index, P.columns).astype("float32").to_parquet(D / "venues_weights.parquet")
x = Z.mean(axis=1)
print("== equal parts of the three books:", st(x), yr(x), "weekly t", tt(x), "no best year", ex_best(x))
