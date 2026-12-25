"""Prints what the averaged forms hold in 2026 and 2027, from the same ranking as the yearly picks."""
from carry import *
G = pd.read_pickle(cc.D.replace("carry/data", "review_carry/data") + "grid_feas.pkl"); tb = pd.Series(TB, IDX).reindex(G.index)
for y in (2022, 2023, 2024, 2025, 2026, 2027): m = G.index.year < y; print(y, [tuple(float(x) for x in c) for c in G[m].sub(tb[m], axis=0).mean().nlargest(5).index])
P = {y: [(int(a), int(b), int(c), float(e), bool(f)) for a, b, c, e, f in G[G.index.year < max(y, 2021)].sub(tb[G.index.year < max(y, 2021)], axis=0).mean().sort_values(ascending=False, kind="stable").index[:5]] for y in range(2020, 2027)}
r = run(lambda y: P[y])["2021":]; r2 = run(lambda y: P[y], mult=2.)["2021":]; show("best 5 each January", r, r2); save("small_coin_carry_five", r); trial("small_coin_carry", "final: best 5", 5, st(r), st(r2))
print("daily", round(float((r > 0).mean()), 3), "weekly", round(float(((1 + r).resample("W").prod() > 1).mean()), 3), "monthly", round(float(((1 + r).resample("ME").prod() > 1).mean()), 3), "worst day", r.idxmin().date(), round(float(r.min()) * 100, 2))
for n in ("flow_machine_two_layers", "flow_machine_live", "unlock_short_five", "unlock_short_live", "miner_all_three_bands", "miner_all_live"):
    x = pd.read_csv(H / f"returns_{n}.csv", index_col=0, parse_dates=True).ret; a = x[x != 0]; print(n, st(x), "daily", round(float((a > 0).mean()), 3), "weekly", round(float(((1 + x).resample("W").prod() > 1).mean()), 3), "monthly", round(float(((1 + x).resample("ME").prod() > 1).mean()), 3), "worst day", x.idxmin().date(), round(float(x.min()) * 100, 2))
