from sim import *
o = pd.concat([pd.read_csv(D / f"strong_{h}.csv") for h in (5, 21, 63)]); print(len(o))
for c in ("score", "U", "H", "N", "keep", "how"): print(o.groupby(c)[["over_a", "over_b", "over", "alpha", "t", "sh", "cagr", "dd", "turn"]].mean().round(2).to_string())
print(o.sort_values("t").tail(10).round(2).to_string())
