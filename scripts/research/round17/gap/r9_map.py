"""Who closes the gap when the perp is below spot: the perp rising, or the spot falling? Odd quarters only. From the next open."""
import numpy as np
import pandas as pd
from common import H, Panel
from edge_map_fn import events

P = Panel("design", "po pc so sc pr fr pq")
g = P.pc / P.sc - 1
odd = np.asarray(P.idx.quarter % 2 == 1)
btc = P.po[:, list(P.syms).index("BTCUSDT")]
lr = np.diff(np.log(P.po), axis=0)
mkt = np.r_[0, np.nancumsum(np.nanmedian(np.where(np.isfinite(lr), lr, np.nan), 1))]           # median perp, hourly, cumulated
rows = []
for x in (.005, .01, .015, .02, .03, .05):
    for conf in (0, 1):
        c = (g < -x) & odd[:, None]
        if conf:
            c &= P.pr < -x / 2
        t, j = events(c).T
        go = P.po[t + 1, j] / P.so[t + 1, j] - 1
        for h in (1, 4, 24):
            pl = P.po[t + 1 + h, j] / P.po[t + 1, j] - 1
            sp = P.so[t + 1 + h, j] / P.so[t + 1, j] - 1
            mk = np.exp(mkt[t + 1 + h] - mkt[t + 1]) - 1
            fr = -np.nansum([P.fr[t + 1 + q, j] for q in range(1, h + 1)], 0)
            hd = pl - mk + fr
            f = np.isfinite(hd)
            day = pd.Series(hd[f] * 100).groupby(t[f] // 24).mean()
            rows.append(dict(x=x * 100, prem=conf, h=h, n=f.sum(), days=len(day), gap_open=np.nanmean(go) * 100, perp=np.nanmean(pl) * 100, spot=np.nanmean(sp) * 100, market=mk.mean() * 100, funding=np.nanmean(fr) * 100,
                             hedged=np.nanmean(hd) * 100, med=np.nanmedian(hd) * 100, win=(hd[f] > .0044).mean() * 100, day_mean=day.mean(), day_t=day.mean() / day.std() * len(day) ** .5))
print(pd.DataFrame(rows).round(2).to_string(index=False))
