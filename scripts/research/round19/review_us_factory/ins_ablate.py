"""How much of the scorecard depends on which facts were put in the model. Uses the lab's fact table; my simulator would give the same to 0.3 points."""
import sys, warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "us_factory"))
import sim as S, ridge2 as G, numpy as np
S.SPREAD = True; F0, names = G.F.copy(), list(G.names); Y = {h: np.asarray(G.f[f"a{h}"].clip(-.3, .5) - G.cost) for h in G.H}
def run(keep, **k):
    G.F = F0[:, [names.index(n) for n in keep]]; Q = {h: G.score(h, Y[h])[0] for h in G.H}; s = G.book(Q, **k).mean(axis=1); return tuple(G.stats(s).values()), G.by_year(s)
print("all facts", *run(names), flush=True)
made = ["sm3", "fr3", "nodpm"]; print("without the three combinations", made, *run([n for n in names if n not in made]), flush=True)
print("without them and offer/reg/tenq/k8/d13", run([n for n in names if n not in made + ["offer", "reg", "tenq", "k8", "d13"]])[0], flush=True)
for n in names: print("without", n, run([x for x in names if x != n])[0], flush=True)
rng = np.random.default_rng(3); a = [run(list(rng.choice(names, 20, replace=False)))[0] for _ in range(25)]; c = np.array([x[0] for x in a]); print("25 random sets of 20 of the 28 facts: a year, min/25/50/75/max", np.quantile(c, [0, .25, .5, .75, 1]).round(1), "Sharpe median", np.median([x[1] for x in a]))
