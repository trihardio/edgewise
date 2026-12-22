"""Design only: Flow Book, average trend sleeve and the three-fact blend, each scaled to equal trailing risk, in mixes."""
import numpy as np
import pandas as pd

import blend as L
import score as S
import trend as T
import facts as X

B = L.B
S_ = {}
for k in (1, 2):
    tr = {sd: sum(T.weights(U, lb, sd) for U in T.SET.values() for lb in T.LB.values()) / 6 for sd in ("long/flat", "long/short")}
    S_[k] = pd.DataFrame({"flow": B.pnl(L.WF, k), "blend": B.pnl(L.ens(L.SETS["spot taker + skew + rmom"]), k),
                          "trend LF": B.pnl(tr["long/flat"], k), "trend LS": B.pnl(tr["long/short"], k)})["2020-09":]
print(S_[1].corr().round(2).to_string())
rows = []
for names in (["flow"], ["trend LF"], ["trend LS"], ["blend"], ["flow", "blend"], ["flow", "trend LF"], ["flow", "trend LS"],
              ["flow", "blend", "trend LF"], ["flow", "blend", "trend LS"]):
    r = dict(mix=" + ".join(names))
    for k in (1, 2):
        d = S_[k]
        q = (.10 / np.sqrt(365) / S_[1].rolling(90, min_periods=30).std().shift(1)).clip(upper=5)
        ok = q.notna().all(axis=1)
        x = (q * d)[names].mean(axis=1)[ok]
        if k == 1:
            s = X.K.stat(x)
            m, a = x.resample("ME").sum(), L.alt.reindex(x.index).resample("ME").sum()
            r |= dict(sr=s["sr"], yr=s["yr"], dd=s["dd"], mwin=s["mwin"], altup=m[a > 0].mean() * 100, altdn=m[a <= 0].mean() * 100,
                      by=" ".join(f"{str(y)[2:]}:{v:+.0f}" for y, v in (x.groupby(x.index.year).sum() * 100).items()))
        else:
            r["sr2x"] = S.sr(x)
    rows.append(r)
d = pd.DataFrame(rows)
d.to_csv(X.HERE / "out/mix_design.csv", index=False)
print(d.round(2).to_string(index=False))
