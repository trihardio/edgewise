"""12. The cut after a fall: neighbours, and against a constant smaller size with the same bad case (the luck check for a rule that only lowers exposure). Coins 2x, seeds 21 and 22."""
import numpy as np, pandas as pd
from sim import *
from r4 import once, hyst
o = []
for s in (21, 22):
    for c, e in (("plan", None), ("half", [.5] * 6)):
        X, hit, out, _ = paths(s, 3000, edge=e)
        for cut in (.10, .125, .15, .175, .20):
            for back in (.3, .55, .8):
                for size in (0., .25, .5, .7): 
                    if (cut != .15 and back != .55) and size != .5: continue
                    W, p = run(X, W27, L(2.), hit, out, scale=once(hyst(cut, cut * back, size))); o.append(dict(seed=s, case=c, rule="cut", cut=cut, back=back, size=size, **score(W)))
        for k in (1., .95, .9, .85, .8, .75, .7): W, p = run(X, W27 * k, L(2.), hit, out); o.append(dict(seed=s, case=c, rule="constant", cut=k, back=0, size=k, **score(W)))
d = pd.DataFrame(o); d.to_csv(H / "data/r12.csv", index=False); m = d.groupby(["case", "rule", "cut", "back", "size"])[["yr", "log", "bad", "half"]].mean().reset_index()
for c in ("plan", "half"):
    k = m[(m.case == c) & (m.rule == "constant")].sort_values("bad"); r = m[(m.case == c) & (m.rule == "cut")].copy(); r["over"] = r.yr - np.interp(r.bad, k.bad, k.yr); r["over_log"] = r.log - np.interp(r.bad, k.bad, k.log); print(c, "constant size:", " ".join(f"{a:.2f}:{b:.1f}/{z:.1f}" for a, b, z in zip(k.cut, k.yr, k.bad))); print("gain over a constant smaller size with the same bad case: least, middle, most", r.over.min().round(2), r.over.median().round(2), r.over.max().round(2), "| rules that lose:", int((r.over < 0).sum()), "of", len(r)); print(r[r.back == .55].pivot(index="cut", columns="size", values="over").round(2).to_string()); print(r[r.back == .55].pivot(index="cut", columns="size", values="bad").round(1).to_string())
