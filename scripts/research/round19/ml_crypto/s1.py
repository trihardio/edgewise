"""Stage 1: do trees on the 72 ready daily facts beat a line? Horizons 1..28 days."""
from base import *
P = Panel(); L = pd.read_parquet(ME.parent / "flowbook/data/long.parquet")
cols = [c for c in L if c not in META]
print(len(L), len(cols))
R = {}
for h in (1, 3, 7, 14, 28):
    for model, kind in (("ridge", "volz"), ("lgb", "volz"), ("lgb", "rank")):
        t = time.time(); v = roll(P, L, cols, h, kind, model); R[f"{model}_{kind}_{h}"] = v; S = wide(P, L, v)
        ic = pd.Series(v).groupby(L.d.to_numpy()).corr(L[f"y{h}"], method="spearman")
        for H in sorted({h, max(h, 7)}):
            T = book(P, S, H); x, tu = pnl(P, T, parts=True)
            log("s1", f"{model} {kind} h{h} H{H} ic{ic.mean():.3f} to{tu['2022':].mean():.2f}", x)
pd.DataFrame(R).to_parquet(ME / "data/s1.parquet")
