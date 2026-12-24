"""Does merely having a value predict the return? Members with a funding / premium / spot value against members without, equal money each side, before costs. The five open-interest facts that broke round 20's miner are not in this panel at all."""
from hm import *
for nm in ("fu", "pr", "sq", "oc", "jc"):
    R = []
    for Y in range(2021, 2027):
        c = Chunk(Y); h = np.isfinite(c.X[c.names.index(nm)]) & c.u; m = c.u & ~h; a, b = h.sum(0), m.sum(0); ok = (a >= 3) & (b >= 3); w = np.where(h, 1 / np.maximum(a, 1), 0) - np.where(m, 1 / np.maximum(b, 1), 0); g = np.zeros(c.T, np.float32); g[1:] = np.where(ok[:-1], (w[:, :-1] * c.net[:, 1:]).sum(0), 0) * .5; R.append(pd.Series(c.day(g), c.days))
    x = pd.concat(R); print(nm, "has a value minus has none: Sharpe", round(float(x.mean() / x.std() * 365 ** .5), 2) if x.std() > 0 else None, "days with both", int((x != 0).sum()), years(x))
