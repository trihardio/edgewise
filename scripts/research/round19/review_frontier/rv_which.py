"""Which repair changes the yearly choice: price, dollars so far, or trade count."""
import sys; import rv_fix as F, numpy as np, pandas as pd
for nm, cs in {"only dollars so far": ["cum"], "only trade count": ["k7"], "only last price": ["last"], "dollars and count": ["cum", "k7"]}.items():
    f = F.r0.copy(); f.loc[F.have, cs] = F.g.loc[F.have, cs]; f = f[f.k7 >= 3]; F.run(f, nm, extras=(0.,))
