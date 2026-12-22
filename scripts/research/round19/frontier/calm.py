"""The one wallet filter that held: calm, old, rising. Who are they, and how much of the gain is one wallet?"""
from vault_pick import *
import json
V = load("wallet_hist.jsonl"); I, J, E, K, L = grid(V); mine = 2e4; use = {}; n = []
for g in range(18, len(G) - 1):
    f = feats(V, G[g], mine); s = SCORES["calm_up"](f).dropna().nlargest(20) if len(f) >= 8 else []; n.append(len(s))
    for i in (s.index if len(s) else []): use.setdefault(i, []).append(g)
print("picks a week", np.mean(n[40:]).round(1), "wallets ever picked", len(use))
r0 = run(V, I, SCORES["calm_up"], 20, mine, fee=0); print("base ", stat(r0)); print("harsh", stat(run(V, J, SCORES["calm_up"], 20, mine, fee=0)))
c = {i: np.exp(np.nansum([I[i, g + 1] - I[i, g] for g in gs])) - 1 for i, gs in use.items()}; t = sorted(c, key=c.get)[::-1]
print("best", [(V[i]["a"][:8], round(c[i], 2), len(use[i]), f"vlm {V[i]['vlm'] / 1e6:.0f}M", f"eq {np.median(V[i]['e']) / 1e3:.0f}k") for i in t[:6]]); print("worst", [(V[i]["a"][:8], round(c[i], 2), len(use[i])) for i in t[-4:]]); print("picked wallets up", np.mean([x > 0 for x in c.values()]).round(2))
for k in (1, 3, 5):
    I2 = I.copy()
    for i in t[:k]: I2[i] = np.where(np.isfinite(I[i]), 0, np.nan)
    print(f"best {k} flat", stat(run(V, I2, SCORES["calm_up"], 20, mine, fee=0)))
for a, b in ((.1, 90), (.2, 90), (.15, 45), (.15, 180), (.3, 90)):
    print(f"mdd<{a} age>{b}", stat(run(V, I, lambda f: f.sr.where((f.mdd < a) & (f.r30 > 0) & (f.age > b)), 20, mine, fee=0)))
json.dump([[V[i]["a"], V[i]["t"][0]] for i in use], open("data/calm_list.json", "w"))
