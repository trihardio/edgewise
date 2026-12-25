"""Flow Machine: the best two layers of every January, by the same past Sharpe as the live pick."""
exec(open("scripts/research/round23/all_versions/flow.py", encoding="utf-8").read().split("X = L(")[0])
P2 = {y: sorted(HH, key=lambda k: -sh(HH[k]["2020-09":f"{y - 1}-12-31"])) for y in range(2022, 2028)}; print({y: [(k, round(float(sh(HH[k]["2020-09":f"{y - 1}-12-31"]) * 365 ** .5), 2)) for k in v] for y, v in P2.items()})
X = L("blind_t2"); D = {k: fn(X) for k, fn in LAY.items()}; base = do("layer picked each January (live)", chained(D, ch), 1)
for n in (2, 3):
    D2 = {y: sum(D[k] for k in P2[y][:n]) / n for y in P2}; r = do(f"best {n} layers each January", chained(D2, {y: y for y in range(2022, 2027)}), n)
    print("   minus live, t:", *map(float, diff_t(r, base)), "| at equal swings", *map(float, diff_t(r * float(base.std() / r.std()), base)), flush=True)
    if n == 2: common.save("flow_machine_two_layers", r)
common.save("flow_machine_live", base)
