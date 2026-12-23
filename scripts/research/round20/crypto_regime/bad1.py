"""When does the equal-risk mix of the nine do badly: known-before states, and what happens in the same week."""
import numpy as np, pandas as pd
from lib import *
from w1 import R, F, DAYS, WK, BASE, daily, norm, V
W22 = BASE; m = run(daily(W22), R.reindex(DAYS)); m.to_frame("ret").to_csv(D / "mix_base.csv", index_label="date")
w = m.rolling(7).sum().shift(-6).loc[WK]; Fw = F.shift(1).reindex(WK)
P = F.rolling(730, min_periods=180).rank(pct=True).shift(1).reindex(WK)
print("weekly mix %: mean", round(100 * w.mean(), 2), "sd", round(100 * w.std(), 2), "losing weeks", round((w < 0).mean(), 2), "n", w.notna().sum())
print("next week's mix (%) by third of each known fact: low mid high | and in 22-23, 24-26 high minus low")
o = []
for f in F:
    t = pd.cut(P[f], [0, 1 / 3, 2 / 3, 1.01], labels=False); a = [100 * w[t == i].mean() for i in range(3)]; h = [100 * (w[(t == 2) & s].mean() - w[(t == 0) & s].mean()) for s in (WK < "2024", WK >= "2024")]
    o.append((f, *np.round(a, 2), *np.round(h, 2), round(a[2] - a[0], 2)))
print(pd.DataFrame(o, columns="fact low mid high d22_23 d24_26 all".split()).sort_values("all").to_string(index=False))
G = F.reindex(DAYS); C = pd.DataFrame({"btc": G.btc7.shift(-6).loc[WK], "alt_minus_btc": G.altbtc7.shift(-6).loc[WK], "disp7": G.disp7.shift(-6).loc[WK], "topdisp": G.topdisp.shift(-6).loc[WK], "taker": G.taker7.shift(-6).loc[WK], "fund": G.fund7.shift(-6).loc[WK]})
C["absbtc"] = C.btc.abs(); C["alt"] = C.btc + C.alt_minus_btc; C["absalt"] = C.alt.abs()
print("same-week rank correlation with mix and with each book"); r7 = R.reindex(DAYS).rolling(7).sum().shift(-6).loc[WK]; r7["MIX"] = w
print((100 * C.rank().apply(lambda x: r7.rank().corrwith(x))).round(0).to_string())
q = pd.qcut(C.alt, 5, labels=False); print("mix % by fifth of the same week's alt move", (100 * w.groupby(q).mean()).round(2).tolist(), "alt", (100 * C.alt.groupby(q).mean()).round(0).tolist())
b = w.nsmallest(12); print(pd.concat([100 * b, 100 * C.loc[b.index, ["btc", "alt", "disp7"]], 100 * r7.loc[b.index, NM]], axis=1).round(1).to_string())
