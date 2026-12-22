"""Robustness of the claimed chain: leave one rule family out (picks redone), pools of textbook rules, entry one session late, stock groups."""
from idx_final import *
fam = [x for x in f if x not in ("52w", "rl")]
for x in fam: pools["no " + x] = g(*[y for y in fam if y != x])
pools["textbook"] = g("turtle", "squeeze", "pdh", "gapdn", "harm"); pools["calm+elliott"] = g("calm", "elliott")
P = {int(k): v for k, v in json.load(open(HERE / "data/fin_picks.json")).items()}; use = sorted(set(sum(P.values(), [])))
for p in list(pools)[5:]: r, _ = chain(grid(p)); print(f"{p:14s} {fmt(r)} | 08-17 {fmt(r[:'2017'])} | 18-26 {fmt(r['2018':])}", flush=True)
half = np.array([hash(s) % 2 for s in Z["sym"]]) if False else np.arange(len(Z["sym"])) % 2
for h in (0, 1): pools[f"half{h}"] = pools["weak"] & (half[ev[:, 1]] == h); r, _ = chain(grid(f"half{h}")); print(f"stocks half {h}   {fmt(r)}", flush=True)
pools["5bn"] = pools["weak"] & (Z["val20"][ev[:, 0], ev[:, 1]] >= 5e9); r, _ = chain(grid("5bn")); print(f"Rp 5 bn+ a day  {fmt(r)} | {yr(r)}", flush=True)
I = ind(Z); X = {"t60tr3": (60, 3, None), "t126ma100": (126, 4, "m100"), "t250ma200": (250, 5, "m200"), "t250ma100": (250, 0, "m100")}
for v, a in X.items():
    Q = np.full((len(ev), 4), np.nan)
    for i in np.where(pools["weak"])[0]:
        w = trade(Z, I, ev[i, 0], ev[i, 1], *a, stop=3., delay=1)
        if w: Q[i] = w
    q["X_" + v] = Q
r, _ = chain(grid("weak", cols=use), picks=P); print(f"one session late {fmt(r)}")
