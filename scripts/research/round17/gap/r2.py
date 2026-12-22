"""R2 stamp capture: open the pair 1 hour before a stamp when the mean premium since the last stamp says the rate will be above F.
Event view: gross gain (gap change + funding) after 1, 3, 9 stamps. One event a coin per horizon (no overlap)."""
import numpy as np
import pandas as pd
from common import H, Panel, roll_med_daily

P = Panel("design", "po pc so sc pq sq pr fr")
liq = (np.nan_to_num(roll_med_daily(P.pq)) >= 5e6) & (np.nan_to_num(roll_med_daily(P.sq)) >= 1e6)
pm = pd.DataFrame(P.pr).rolling(7, min_periods=5).mean().to_numpy()
est = pm + np.clip(1e-4 - pm, -5e-4, 5e-4)
S = np.arange(24 * 60, len(P.idx) - 24 * 8, 8)                                     # stamps 00, 08, 16 UTC
CF, side = np.nancumsum(np.nan_to_num(P.fr), 0), P.side()
t = S - 2                                                                          # last closed bar; trade at the open of S-1
ok = liq[t] & np.isfinite(P.so[S - 1]) & np.isfinite(P.po[S - 1])
a = est[t]
fin = ok & np.isfinite(a) & np.isfinite(P.fr[S])
print("estimate against the paid rate: corr %.3f" % np.corrcoef(a[fin], P.fr[S][fin])[0, 1])
rows = []
for lo, hi in ((.0005, .001), (.001, .002), (.002, .003), (.003, .005), (.005, .1)):
    for ns in (1, 3, 9):
        ev = []
        for j in range(a.shape[1]):
            last = -99
            for i in np.flatnonzero(ok[:, j] & (a[:, j] > lo) & (a[:, j] <= hi)):
                if i - last >= ns:
                    ev.append((i, j))
                    last = i
        i, j = np.array(ev).T
        u, e = S[i] - 1, S[i] + 8 * (ns - 1) + 1                                    # out at the open one hour after the last stamp
        gap = ((P.so[e, j] - P.so[u, j]) - (P.po[e, j] - P.po[u, j])) / P.so[u, j]
        fu = CF[e, j] - CF[u, j]
        net = gap + fu - 2 * side[j]
        d = pd.DataFrame(dict(net=net * 100, gap=gap * 100, fu=fu * 100, y=P.idx[u].year, q=np.where(P.idx[u].quarter % 2 == 1, "odd", "even"))).dropna()
        r = dict(est=f"{lo*100:.2f}-{hi*100:.2f}%", stamps=ns, n=len(d), g_in=np.nanmean(P.po[u, j] / P.so[u, j] - 1) * 100, gap=d.gap.mean(), fund=d.fu.mean())
        for q in ("odd", "even"):
            z = d[d.q == q].net
            r[f"net_{q}"], r[f"win_{q}"] = z.mean(), (z > 0).mean() * 100
        for y, z in d.groupby("y").net:
            r[f"{y}"] = f"{z.mean():+.2f}/{len(z)}"
        rows.append(r)
t = pd.DataFrame(rows).round(2)
t.to_csv(H / "r2.csv", index=False)
print(t.to_string(index=False))
