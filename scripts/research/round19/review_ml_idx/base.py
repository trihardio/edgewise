"""Simulator check on plain strength, before any net."""
from sim import *
d = np.load(ME / "data/facts.npz"); s = np.full((T, len(names)), np.nan); s[d["i"], d["j"]] = np.nan_to_num(d["sg"], nan=-9); g = d["br50"]
for lab, kw in {"strength 10/40 gate": {}, "strength 3/12 always": dict(n=3, keep=12, use_gate=False), "10/40 always": dict(use_gate=False)}.items():
    r = sim(s, g, **kw); print(f"{lab:22}", stat(r), {k: round(float(v), 2) for k, v in r.attrs.items()})
