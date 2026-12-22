"""R8: margin of the shorts. loss = open loss of all shorts as a share of the account (the spot side holds the same gain, but in another wallet). A pair is closed when the coin is at cap x entry."""
import numpy as np
import pandas as pd
import engine as E
from common import H
from r8m import P, a, b, f3, f7, g, liq, mexit

mx = mexit(.015)
rows = []
en, lv = liq & (np.abs(g) < .002) & (f7 > 0) & (f3 > 0), f3 < -.001
for cap in (1.15, 1.25, 1.35, 1.5, 2.0):
    h, tr = E.run(P, en, lv, f7, a, b, slots=30, maxh=24 * 120, mx=mx, cap=cap)
    for q, o in (("odd", True), ("even", False)):
        rows.append(dict(cap=cap, q=q, **E.stats(h, tr, odd=o)))
    rows[-1].update({str(y)[2:]: z.sum() * 100 for y, z in h.ret.groupby(h.index.year)}, max_loss=h.loss.max() * 100, h_over15=(h.loss > .15).mean() * 100)
    h.to_parquet(H / f"cache/r8cap_{cap}.parquet")
    tr.to_parquet(H / f"cache/r8cap_{cap}_tr.parquet")
t = pd.DataFrame(rows).round(1)
t.to_csv(H / "r8cap.csv", index=False)
print(t[["cap", "q", "n", "green", "weeks", "worst", "win", "need", "net", "hold_h", "yr", "dd", "20", "21", "22", "23", "max_loss", "h_over15"]].to_string(index=False))
