"""Stage 4: trees with the lesson of stage 3 (shrink hard, hold every coin, weight by 1/vol)."""
from opt import *
P = Panel(); L = pd.read_parquet(ME.parent / "flowbook/data/long.parquet"); cols = [c for c in L if c not in META]
V = pd.read_parquet(ME / "data/s1.parquet"); R = {}
def go(nm, v, Hs=(7, 14)):
    for H in Hs:
        x, tu = pnl(P, lin(P, wide(P, L, v), H=H), parts=True); log("s4", f"{nm} lin H{H} to{tu['2022':].mean():.2f}", x)
for k in ("ridge_volz_7", "lgb_volz_7", "lgb_volz_14", "lgb_rank_14", "lgb_volz_28"): go("s1 " + k, V[k].to_numpy())
C = {"boost lr.01 n100 ff.1 d3": (dict(learning_rate=.01, num_leaves=8, feature_fraction=.1, min_data_in_leaf=4000), 100),
     "boost lr.01 n400 ff.05 d2": (dict(learning_rate=.01, num_leaves=4, feature_fraction=.05, min_data_in_leaf=4000), 400),
     "rf stumps ff.05": (dict(boosting="rf", num_leaves=2, feature_fraction=.05, min_data_in_leaf=4000), 400),
     "rf l8 ff.1": (dict(boosting="rf", num_leaves=8, feature_fraction=.1, min_data_in_leaf=4000), 300),
     "rf l32 ff.1": (dict(boosting="rf", num_leaves=32, feature_fraction=.1, min_data_in_leaf=1500), 300)}
for h in (7, 14):
    for nm, (par, n) in C.items():
        v = roll(P, L, cols, h, "volz", par=par, rounds=n); R[f"{nm} h{h}"] = v; go(f"{nm} h{h}", v, (14,))
pd.DataFrame(R).to_parquet(ME / "data/s4.parquet")
