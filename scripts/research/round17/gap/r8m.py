"""R8 with the crash exit decided on one-minute closes (fill = mean of the next minute), against the hourly exit and no exit. Entry on hourly closes."""
import itertools
import numpy as np
import pandas as pd
from common import H, Panel, roll_med_daily
import engine as E

P = Panel("design", "po pc so sc pr fr pq sq")
g = P.pc / P.sc - 1
liq = (np.nan_to_num(roll_med_daily(P.pq)) >= 5e6) & (np.nan_to_num(roll_med_daily(P.sq)) >= 1e6)
f = pd.DataFrame(np.nan_to_num(P.fr))
f7, f3 = (f.rolling(24 * d, min_periods=24 * d).sum().to_numpy() / d for d in (7, 3))
a, b = pd.Timestamp("2020-09-01", tz="UTC"), P.idx[-1]
O = pd.read_parquet(H / "cache/m1out_design.parquet")
col = {s: j for j, s in enumerate(P.syms)}


def mexit(x, late=True):
    q = O[O.x == x]
    m = [np.full(g.shape, np.nan, np.float32) for _ in range(2)]
    u, j = P.idx.searchsorted(q.t, side="right") - 1, q.sym.map(col).to_numpy()
    m[0][u, j], m[1][u, j] = (q.vso, q.vpo) if late else (q.so, q.po)
    return m


if __name__ == "__main__":
    rows, keep = [], {}
    for (lab, X, mx), (F, L), slots in itertools.product((("none", None, None), ("1h", .01, None), ("1m", .01, mexit(.01)), ("1m", .015, mexit(.015)), ("1m", .02, mexit(.02)), ("1m", .03, mexit(.03))),
                                                         ((-1, -1), (.0002, -.0002), (.0005, 0.0)), (50,)):
        en = liq & (np.abs(g) < .002) & (f7 > F) & (f3 > F)
        lv = f3 < L if L > -1 else np.zeros_like(liq)
        if lab == "1h":
            lv = lv | ((g < -X) & (P.pr < -X / 2))
        h, tr = E.run(P, en, lv, f7, a, b, slots=slots, maxh=24 * 60, mx=mx)
        for q, o in (("odd", True), ("even", False)):
            rows.append(dict(exit=lab, X=(X or 0) * 100, F=F * 100, q=q, **E.stats(h, tr, odd=o)))
        rows[-1].update({str(y)[2:]: z.sum() * 100 for y, z in h.ret.groupby(h.index.year)})
    t = pd.DataFrame(rows)
    t.to_csv(H / "r8m.csv", index=False)
    print(t.round(2).drop(columns=["best", "days_on", "med", "n_yr"]).to_string(index=False))
