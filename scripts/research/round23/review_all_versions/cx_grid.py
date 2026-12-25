"""All 72 versions, each alone in its own account, from 2020; argument: cost multiple, days late."""
import sys, time
from cx import *
mult, lag = float(sys.argv[1]), int(sys.argv[2]); t = time.time(); f = HERE / f"data/grid_{mult:g}_{lag}.pkl"
G = {v: account({y: [v] for y in range(2020, 2027)}, "2020-01-01", mult=mult, lag=lag) for v in SETTINGS}
G = pd.DataFrame(G); G.to_pickle(f); print(f.name, G.shape, round(time.time() - t), "s")
if mult == 1 and lag == 0:
    old = pd.read_pickle(ROOT / "scripts/research/round20/review_carry/data/grid_feas.pkl"); old.columns = [tuple(c) for c in old.columns]
    gap = {v: (old[v].sum() - G[v].sum()) * 100 for v in SETTINGS}; print("sum of returns, round 20 review minus mine, points over all years: worst", max(gap.values(), key=abs), "mean", np.mean(list(gap.values())))
