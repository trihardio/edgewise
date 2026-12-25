"""One case: only the Flow Book dies, on the first day or on a random day of the first year; the other five live. Coins at 2x and 1x, 3 seeds."""
from s9 import *
rows = []
for case in ("Flow dies on day 1", "Flow dies in year 1"):
    for sd in (27, 28, 29):
        wd = world(0., sd); r, al, *_ = wd; g = np.random.default_rng(sd); die = np.zeros(NP, int) if "day 1" in case else g.integers(0, 365, NP); dead = np.arange(DAYS)[None] >= die[:, None]; mm = r[:, :, 0].mean(1) * 0; r[:, :, 0] -= (dead * (PLAN[0] + FEE[0]) / 365).astype(np.float32); al = al.copy(); al = np.array(np.broadcast_to(al, r.shape)); al[:, :, 0] = ~dead; w2 = (r, al, *wd[2:]); one = np.ones(r.shape, bool)
        for nm, on in {"never": one, "fall 1.25": fallp(w2, [1.25] * 6, .5), "fall 1.0": fallp(w2, [1.] * 6, .5), "fall 1.25, Flow only": np.where(np.arange(6) == 0, fallp(w2, [1.25] * 6, .5), True), "at once": al}.items():
            for fc in (1., 2.): rows.append([case, nm, fc, *acc(on, w2, mixw(WS[fc], fc, "bills"), fc, True)[:2]])
        del wd, r, al, w2
d = pd.DataFrame(rows, columns=["case", "rule", "coins", "plan", "bad"]); print(d.groupby(["coins", "case", "rule"], sort=False).mean().round(1).to_string()); log([["s13 Flow dies alone", f"{i}", round(v, 2), "plan"] for i, v in d.groupby(["coins", "case", "rule"]).plan.mean().items()])
