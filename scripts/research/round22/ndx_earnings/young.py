"""The table holds names that were worth $700m for 60+ sessions at ANY time (hindsight for new names). Plain rule without names that had not reached 60 such sessions yet."""
from echo import *
M = np.nan_to_num(np.array(MC)) >= 7e8; c = np.cumsum(M, 0, dtype="i4"); g = v[(v.spm.abs() > 2) & (v.dv < 1e8)].copy(); y_ = c[g.t - 1, g.q] < 60
show("plain rule >2", run(g, g.spm, px="r_o30", rt=10e-4)); h = g[~y_]; show("without names under 60 sessions", run(h, h.spm, px="r_o30", rt=10e-4)); print("trades left out", int(y_.sum()), "of", len(g), "their move %+.0f bps against %+.0f" % tuple(1e4 * (np.sign(q_.spm) * q_.r_o30).clip(-.3, .3).mean() for q_ in (g[y_], h)))
