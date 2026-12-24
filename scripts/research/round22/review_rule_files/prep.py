"""Panel checks by year and a compact copy: data/p.npz (float32, days x names)."""
import pickle
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; R = H.parent
d = pickle.load(open(R / "idx_dead/data/panel_repaired.pkl", "rb"))
ix, co = d["C"].index, d["C"].columns
assert all(d[k].columns.equals(co) and d[k].index.equals(ix) for k in "OHLCRVD")
a = {k: d[k].to_numpy("float32") for k in "OHLCRVD"}
print(ix[0], ix[-1], len(co), list(co[:4]), "X", d["X"].iloc[[0, -1]].round(1).tolist(), "D nonzero", int((np.nan_to_num(a["D"]) != 0).sum()))
O, Hi, L, C, Rr, V = (a[k] for k in "OHLCRV")
y = ix.year.to_numpy(); has = np.isfinite(C)
pc = pd.DataFrame(C).ffill().shift(1).to_numpy(); r = C / pc - 1
rows = []
for q in range(2004, 2027):
    m = y == q; h = has[m]; n = h.sum()
    if not n: continue
    f = lambda z: round(float((z[m] & h).sum() / n), 4)
    rows.append([q, int(h.any(0).sum()), n, f(~np.isfinite(O)), f(O == C), f(O == pc), f((Hi == L)), f(V == 0), int(((np.abs(r) > .4)[m] & h).sum()),
                 int(((O > Hi * 1.001) | (O < L * .999))[m].sum()), round(float(np.nanmedian((C / Rr)[m])), 3)])
print(pd.DataFrame(rows, columns="year names bars O_nan O=C O=pc H=L V0 jump40 O_out C/R".split()).to_string(index=False))
np.savez(H / "data/p.npz", **a, X=d["X"].to_numpy(float), day=ix.values.astype("datetime64[D]"), sym=np.array([c[4:] for c in co]))
