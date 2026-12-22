"""Does the lab's score quietly need a year of history? And what that does to my own book."""
from cross import *
d = np.load(ME / "data/facts.npz"); g = d["br50"]; S = lab(); mine, _ = load("a"); h = np.cumsum(trd, 0)
q = np.isfinite(mine) & ~np.isfinite(S) & (days.year >= 2011)[:, None]; print("mine-only rows: sessions of history, quantiles", np.quantile(h[q], [.1, .5, .9, .97]), "| share under 253:", round((h[q] < 253).mean(), 3)); k = np.isfinite(S); print("least history with a lab score", np.quantile(h[k & (days.year >= 2020)[:, None]], [0, .001, .01]))
old = np.where(h >= 253, mine, np.nan)
for nm, K in (("ten", dict()), ("three", dict(n=3, keep=12, use_gate=False))):
    for l, s in (("mine, 60 sessions", mine), ("mine, 253 sessions", old), ("mine on lab's rows", np.where(np.isfinite(S), mine, np.nan))): print(f"{nm:6}{l:22}", stat(sim(s, g, **K)))
