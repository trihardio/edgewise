"""Round 20's accounts in the same simulator; how invested Filing Drift's money is; the corrected gain with its error."""
from r5 import *
O = OLD; D0 = dense(R, ["flow2", "lean", "vote", "nthree", "engineA", "filing", "flowc", "leanc", "fasth"]); T = {n: plan(n) for n in HF}
for a in ACC:
    mn, cap, fc, fu = O[a]; w, m = weights(R, 2027, mn, cap, fc, fu); print(a, "round 20", sim(D0, T, w, m, fu)); q = [k if k != "fasth" else "filing" for k in C6]
    if a == "moonshot": q = C6[:5]
    w, m = wt(R, 2027, q, cap, fc, fu); print("  + corrected lists", sim(D0, T, w, m, fu)); x = run(R, C6, *ACC[a][1:], W=wt); o = run(R, *O[a]); g = (np.log1p(x) - np.log1p(o)).to_numpy(); rng = np.random.default_rng(2); b = g[blocks(rng, len(g), (2000, len(g)), 42)].mean(1) * 36500; print("  tested gain, log points a year", round(g.mean() * 36500, 1), "5-95%", np.percentile(b, [5, 95]).round(1), "| lab's lists", round((np.log1p(run(R, *ACC[a])) - np.log1p(o)).mean() * 36500, 1))
