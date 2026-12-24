"""Gate's taker flow by coin (never read before): follow it, fade it, or against Binance's own takers."""
from g2 import *
fr = []
for f in sorted((D / "gate_all").glob("*.parquet")):
    y = pd.read_parquet(f, columns=["t", "long_taker_size", "short_taker_size", "lsr_taker", "open_interest"]); y["coin"] = f.stem; fr.append(y)
y = pd.concat(fr); y = y[y.t < "2026-12-24"]; q = lambda c: y.pivot_table(index="t", columns="coin", values=c, aggfunc="last").astype(float); B_, S_, OC = q("long_taker_size"), q("short_taker_size"), q("open_interest"); T_ = B_ + S_
print("days with taker sizes by year", {int(k): round(float(g.gt(0).mean().mean()), 2) for k, g in T_.groupby(T_.index.year)}); F = {}
for n in (1, 3, 7, 14, 30):
    r = lambda x: x.rolling(n, min_periods=max(1, n // 2)).sum(); F[f"taker{n}"] = P.fact(((r(B_) - r(S_)) / r(T_)).where(r(T_) > 0)); F[f"taker_oi{n}"] = P.fact((r(B_ - S_) / OC.rolling(n, min_periods=1).mean()).where(OC > 0)); F[f"turn{n}"] = P.fact(np.log((r(T_) / n / OC.rolling(n, min_periods=1).mean()).where(lambda v: v > 0)))
sweep(P, "gate_takers", F, {"100": U}, Hs=(3, 7, 14, 28), a="2023-11-15")
