"""Random-score control with the right breadth (the swapped-coin one held 39 names against 70: do not quote it), and the
best-coin test on the Flow Book for scale."""
import numpy as np
import pandas as pd

import blend as L
import score as S

B, f = L.B, L.SETS["spot taker + skew + rmom"]
W = L.ens(f)
x = B.pnl(W)["2020-09":]
for nm, w in (("blend", W), ("Flow Book", L.WF)):
    pc = (w * B.net - w.diff().abs() * B.side)["2020-09":].sum().sort_values(ascending=False)
    v = [S.sr(B.pnl(w.drop(columns=pc.index[:n]).reindex(columns=w.columns, fill_value=0))["2020-09":]) for n in (0, 3, 5, 10)]
    print(nm, "Sharpe without its 0/3/5/10 best coins", np.round(v, 2), "best:", " ".join(c.split(":")[1] for c in pc.index[:5]))
rng, srs, nn = np.random.default_rng(18), [], []
real = {k: B.F[k] for k in f}
for _ in range(100):
    for k in f:      # each fact becomes a slow random walk around zero with the fact's own day-to-day persistence, same gaps
        rk = real[k].rank(axis=1, pct=True)
        a = float(np.nanmedian(rk.iloc[::10].corrwith(rk.shift(1).iloc[::10], axis=1)))
        z = rng.standard_normal(rk.shape)
        z = pd.DataFrame(z, rk.index, rk.columns).ewm(alpha=1 - a, adjust=False).mean()
        B.F[k] = z.where(real[k].notna())
    w = L.ens(f)
    nn.append((w["2021":] != 0).sum(axis=1).mean())
    srs.append(S.sr(B.pnl(w)["2020-09":]))
print(f"random scores: real {S.sr(x):.2f}, median {np.median(srs):.2f}, 95th {np.quantile(srs, .95):.2f}, max {max(srs):.2f}, "
      f"names {np.mean(nn):.0f} against {(W['2021':] != 0).sum(axis=1).mean():.0f}")
