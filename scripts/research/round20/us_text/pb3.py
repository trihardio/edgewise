"""Concentrated short book of the worst filers by the walk-forward score: share of the ranking, fee ceiling, hold band. Hedge IWM 1x."""
from pbook import *
g = pd.read_parquet(W / "grid.parquet"); FE = feemat(); fee = FE[g.t.values, g.j.values]; s = np.load(W / "s_cat_1.npy"); out = []
for sh, bd in ((.01, .02), (.01, .04), (.02, .05)):
    for fc in (.05, .2, 9.):
        S = run(lists(g, s, sh, bd, -1, ok=fee < fc), -1, cap=.05, fee=FE); l, o, by = stats(S["ret"], S["t"], f"{sh}/{bd} fee<{fc}"); print(l, f"| n {S['n'].mean():.0f} gross {S['gross'].mean():.2f} borrow {S['borrow'].mean() * 25200:.1f}%", flush=True)
