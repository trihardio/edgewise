"""Does the curve add to the book? The same yearly choice with the flow versions held at full size when the crop's curve agrees and a third when not."""
from book import *
from curve import S as CV, C6
P0 = pool(F); base = scale(choose(P0)[0]); L0 = report("as claimed", base, start="1998")
key = ["insp 13w", "insp 26w", "blend insp", "sales 13w", "sales 26w", "blend sales", "shipped 13w", "shipped 26w", "blend shipped", "owed", "owed known", "sold and shipped log", "blend owed", "blend all sales"]; G = {}
for cn in ("carry above its 1250 day mean", "carry up over 126 days", "carry up over 252 days"):
    c = CV[cn].rolling(5, min_periods=1).mean()
    for k in key: f = F[k][C6]; G[f"{k} | {cn}"] = f.where((np.sign(c) == np.sign(f)) | c.isna(), f / 3)
P1 = pool(G)
for k, (W, y2) in P1.items(): y = run(W); log("flow sized by curve", k, live(y), y2[live(y).index[0]:])
A = scale(choose(P1)[0]); report("sized by the curve only", A, start="1998"); B2 = scale(choose({**P0, **P1})[0]); L1 = report("both pools", B2, start="1998")
d = (L1 - L0).dropna(); print("difference a year %", round(d.mean() * 25200, 2), "t", round(d.mean() / d.std() * np.sqrt(len(d)), 2))
f = pd.concat({"claimed": run(base), "both pools": run(B2)}, axis=1)["2025-07-15":]; print("fresh days after round 20's archive ended, 15 July 2025 on:", {c: (round(100 * ((1 + f[c]).prod() - 1), 1), round(sr(f[c]), 2)) for c in f})
# round 20's frozen rule on the feed without a key
for i, k in (("blend all sales", "sales"), ("blend insp", "inspections")): y = run(size(F[i][CROP3 := ["CORN", "SOYBEAN", "WHEAT"]])); print("frozen blend", k, "three crops: to July 2025", round(sr(live(y)[:"2025-07-14"]), 2), "after", round(sr(y["2025-07-15":]), 2), stat(y["2025-07-15":]))
