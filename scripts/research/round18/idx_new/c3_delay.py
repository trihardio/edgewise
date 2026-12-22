"""Re-check of the one-session delay: c2's version left the last row empty, which wrote every holding down by half on the last day."""
from book import *
m = load(); f = facts(m); n = dict(m)
for k in ("TR", "R", "prev", "high", "low", "volume"): n[k] = m[k].shift(-1).ffill(limit=1) if k == "TR" else m[k].shift(-1)
for nm, ks in (("F1", ["sue", "ep", "roe"]), ("F2", ["sue", "ep", "dist52"])):
    s = score(m, f, ks, "all"); print(nm, {k: round(v, 2) for k, v in stats(*run(n, s)).items()})
