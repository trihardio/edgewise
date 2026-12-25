"""Reports accepted during the session: bought at that day's close (known since 15:30 at the latest), sold at the next close; by score. Also the hour histogram and what the evening names do on days 2 and 3."""
from rdlib import *
E = cand(); print("hour of acceptance, $500m+:", np.bincount((E.mn[(E.mc >= 5e8)] // 60).astype(int), minlength=24)); Rn = np.load(H.parents[1] / "round22/review_us_dead/data/Rs_new.npy", mmap_mode="r"); base = (E.mc >= 5e8) & (E.hsc < .005) & (E.px >= 2) & (E.age < 3) & (E.yr >= 2014) & (E.e0 > 0) & (E.e0 < T - 4); q = E[base & E.pm & (E.mn < 930)]; print("same-day closes: fill nan open", np.isnan(q.eo).mean().round(2), len(q))
def fw(q, a, b): j = q.j.values; i = q.e0.values; x = np.ones(len(q)); y = np.ones(len(q)); [x.__imul__(1 + np.nan_to_num(Rn[i + k, j])) for k in range(a, b + 1)]; [y.__imul__(1 + IWM[i + k]) for k in range(a, b + 1)]; return x - y
t = lambda x, d: (lambda g: f"{100 * x.mean():+.2f}% (n {len(x)}, by day t {g.mean() / g.std() * len(g) ** .5:.1f})")(pd.Series(x).groupby(d).mean())
for nm, q in (("accepted in the session, bought at the close", q), ("evening or morning reports, from their first close", E[base & E.ok])):
    for a, b, l in ((1, 1, "next day"), (1, 3, "3 days")):
        x = fw(q, a, b)
        for c in "zsg": print(f"{nm}, {l}, {c}:", " | ".join(f"{lo}-{hi} {t(x[(q[c] > lo) & (q[c] <= hi)], q.e0.values[(q[c] > lo) & (q[c] <= hi)])}" for lo, hi in ((.98, 1), (.95, .98), (.9, .95), (0, .5))))
