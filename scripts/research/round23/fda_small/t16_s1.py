"""Short on an S-1 (or 424B3) of a listed drug company; and the flags on Filing Drift's and Insider Scorecard's candidates."""
from bad_news import *
b = events(); b = b[b.f2 < .5]
for fm in ("S-1", "424B3", "424B5"):
    e = pd.read_parquet(W / f"e_{fm}.parquet"); e = e[(e.p >= 1) & (e.mc >= 2e7) & (e.mc < 2e9) & (e.dv > 3e5)]; print(fm, len(e), "fee mean/median", e.fee.mean().round(2), e.fee.median().round(3), "hs", e.hs.mean().round(4), "x21 by year", (100 * e.groupby("y").x21.mean()).round(0).to_dict())
    for fc in (.1, .5, 9): q = e[e.fee < fc]; show(f"{fm} fee<{fc} holds 10/21/42", avg({H: sim(q, H) for H in (10, 21, 42)}), avg({H: sim(q, H, cost=2, borrow=2) for H in (10, 21, 42)}))
s1 = pd.read_parquet(W / "e_S-1.parquet"); s1 = s1[(s1.p >= 1) & (s1.mc >= 2e7) & (s1.mc < 2e9) & (s1.dv > 3e5) & (s1.fee < .5)]; u = pd.concat([b, s1]).sort_values("ent"); show("bad news + S-1, holds 5/10/21", avg({H: sim(u, H) for H in HOLD}), avg({H: sim(u, H, cost=2, borrow=2) for H in HOLD}))
E = pd.read_parquet(W8 / "E_new.parquet"); print(list(E.columns)[:40])
