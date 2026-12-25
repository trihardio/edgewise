"""Miner All: the best few settings of every January; one day late; saved returns."""
exec(open("scripts/research/round23/all_versions/miner.py", encoding="utf-8").read().split("P1 = top(1)")[0])
P1 = top(1); base = do("setting picked each January (live)", lambda y: P1[y], 1)
def cmp(r): print("   minus live, t:", *map(float, diff_t(r, base)), "| 2022-23, 2024-26 apart:", [round(100 * float((r - base)[a:b].mean()) * 365, 1) for a, b in (("2022", "2023"), ("2024", "2026"))], flush=True)
for k in (3, 5, 7): PK = top(k); cmp(do(f"best {k} each January", lambda y: PK[y], k)); print({y: v for y, v in PK.items() if y > 2022} if k == 3 else "")
T3 = [(5, b, 0) for b in (.001, .002, .004)]; r3 = do("3: smooth 5, bands 0.1 0.2 0.4%", lambda y: T3, 3); cmp(r3); save("miner_all_three_bands", r3); save("miner_all_live", base)
for nm, vs in {"2: smooth 5, bands 0.2 0.4%": T3[1:], "3: bands with edge, smooth 5": [(5, b, 1) for b in (.001, .002, .004)], "4: smooth 1 and 5, bands 0.4% both kinds": [(s, .004, e) for s in (1, 5) for e in (0, 1)]}.items(): cmp(do(nm, lambda y: vs, len(vs)))
for s in SM: SM[s] = np.vstack([SM[s][:1] * 0, SM[s][:-1]])
a, b = many(lambda y: P1[y]), many(lambda y: T3); show("a day late: live", a); show("a day late: three bands", b)
