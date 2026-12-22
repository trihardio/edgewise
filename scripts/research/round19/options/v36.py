"""The V36 paper rule (sell the 0.30/0.10 condor, 7 days, DVOL >= its own trailing 365-day median) re-priced on REAL trades, in R."""
from simple import *
O = []
for c in ("BTC", "ETH"):
    C = coin(c); D = SG[c]; med = D.vi.shift(1).rolling(365, min_periods=90).median(); on = D.vi >= med
    for i, t in enumerate(C.ix):
        if t.dayofweek != 4 or t < pd.Timestamp("2019-07-01", tz="UTC") or not np.isfinite(med.iloc[i]) or pick(c, i, 7, 0) is None: continue
        z = tpath(c, i, 7, STR["IC30/10"], info=True)
        if z is None: continue
        x, f = z; K = f["K"] / f["S0"]; w = max(K[2] - K[0], K[1] - K[3]); O.append((c, t.year, bool(on.iloc[i]), x.sum() / (w - f["credit"] + f["cost"]), x.sum() * 100, t))
O = pd.DataFrame(O, columns="c y on R pnl t".split()); A = O[O.on]; w = A.groupby("t").R.mean()
print("V36 on real trades: n", len(A), "mean R", round(A.R.mean(), 3), "t by week", round(w.mean() / w.std() * len(w) ** .5, 2), "win", round((A.R > 0).mean(), 2), "| filter off:", round(O[~O.on].R.mean(), 3)); print(A.groupby("y").R.agg(["mean", "size"]).round(3).T.to_string()); print(A.groupby("c").R.mean().round(3).to_dict())
B = A[A.t < "2021-04-02"]; E2 = A[(A.t >= "2021-04-02") & (A.t < "2024-11-22")]; print("fresh 2019-07..2021-03", round(B.R.mean(), 3), len(B), "| 2021-04..2024-11 (was modelled)", round(E2.R.mean(), 3), len(E2), "| after", round(A[A.t >= "2024-11-22"].R.mean(), 3))
for c in ("BTC", "ETH"):
    D = SG[c].iloc[-1]; print("today", c, D.name, "DVOL", round(D.vi, 1), "p365", round(D.p365, 2), "p180", round(D.p180, 2), "-> long weight", round(float(np.clip(2 * (.75 - (D.p365 + D.p180) / 2), 0, 1)), 2))
