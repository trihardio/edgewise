"""Stage 2: same scores, risk-aware book."""
from opt import *
P = Panel(); L = pd.read_parquet(ME.parent / "flowbook/data/long.parquet", columns=["d", "s"]); V = pd.read_parquet(ME / "data/s1.parquet")
for k in V:
    if k.endswith("_1"):
        continue
    S = wide(P, L, V[k].to_numpy())
    for sh in (.3,):
        T = optbook(P, S, 80, shrink=sh); x, tu = pnl(P, T, parts=True); log("s2", f"{k} opt sh{sh} H7 to{tu['2022':].mean():.2f}", x)
v = sum(V[k].rank(pct=True) for k in V if "lgb_volz" in k); S = wide(P, L, v.to_numpy())
for top in (40, 80, 100):
    for H in (7, 14):
        T = optbook(P, S, top, H=H); x, tu = pnl(P, T, parts=True); log("s2", f"lgb mean top{top} H{H} to{tu['2022':].mean():.2f}", x)
