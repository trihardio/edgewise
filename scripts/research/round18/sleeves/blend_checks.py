"""Try to break the three-fact blend on design years: lookahead, random scores, coins, tiers, legs."""
import numpy as np
import pandas as pd

import blend as L
import facts as X
import score as S

NM = "spot taker + skew + rmom"
B, fb, alt, f = L.B, L.fb, L.alt, L.SETS[NM]
W = L.ens(f)
x = B.pnl(W)["2020-09":]
rng = np.random.default_rng(18)

for d in pd.to_datetime(rng.choice(W["2021-01":].index, 5, replace=False), utc=True):
    b = X.K.Book(seal=d)
    b.F |= X.features(b, "design")
    idx = b.P["close"].index.append(pd.DatetimeIndex([d]))
    b.F = {k: b.F[k].reindex(idx) for k in (*f, "vol30", "age")}
    b.med = b.med.reindex(idx)
    w = sum(b.weights(f, t, h) for t in (40, 80) for h in (7, 14)) / 4
    print("causal", d.date(), f"names {int((W.loc[d] != 0).sum())} largest gap {(w.loc[d] - W.loc[d]).abs().max():.1e}")

rows = []
def add(nm, w):  # noqa: E302
    rows.append(dict(name=nm, **S.judge(B.pnl(w)["2020-09":], fb, alt, B.pnl(w, 2)["2020-09":])))
add("blend", W)  # noqa: E305
add("long leg", W.clip(lower=0))
add("short leg", W.clip(upper=0))
pc = (W * B.net - W.diff().abs() * B.side)["2020-09":].sum().sort_values(ascending=False)
add("without its 10 best coins", W.drop(columns=pc.index[:10]).reindex(columns=W.columns, fill_value=0))
for t, h in ((40, 7), (40, 14), (80, 7), (80, 14), (150, 7)):
    add(f"top {t}, {h} days", B.weights(f, t, h))
add("equal weight", sum(B.weights(f, t, h, iv=False) for t in (40, 80) for h in (7, 14)) / 4)
S.show(rows)
pd.DataFrame(rows).to_csv(X.HERE / "out/blend_checks.csv", index=False)

# random scores with the same persistence: each coin keeps its own three facts, but takes another coin's column
srs = []
cols = np.array(W.columns)
F0 = {k: B.F[k] for k in f}
have = np.array([c for c in cols if F0["skew14"][c].notna().sum() > 60])
for _ in range(60):
    p = dict(zip(have, rng.permutation(have)))
    for k in f:
        B.F[k] = F0[k].rename(columns={v: a for a, v in p.items()})[have].reindex(columns=cols)
    srs.append(S.sr(B.pnl(L.ens(f))["2020-09":]))
print(f"swapped coins: real {S.sr(x):.2f}, median {np.median(srs):.2f}, 95th {np.quantile(srs, .95):.2f}, max {max(srs):.2f}, "
      f"names {np.nanmean((L.ens(f)['2021':] != 0).sum(axis=1)):.0f} against {(W['2021':] != 0).sum(axis=1).mean():.0f}")
