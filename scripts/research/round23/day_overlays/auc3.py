"""A cheaper Opening Auction Pairs: which side pays, how many names, how much expected edge, how liquid. Mean of five draws of the 09:27 miss. $37,000 of US money at half size (the free margin). Everything per $1 of picks (long plus short)."""
from auc2 import *
import itertools
P = pd.read_parquet(D / "auc_picks.parquet"); P = P[(P.d >= "2015") & P.src.str.startswith("own")]; days = pd.DatetimeIndex(np.sort(P.d.unique())); rows, S = [], {}
for side, M, g, adv in itertools.product(("both", "short", "long"), (3, 5, 7, 10), (0, 20, 40, 60, 90), (5e7, 2e8)):
    r1, r2, n = [], [], []
    for i in range(5):
        x = P[P.src == f"own{i}"]; x = x[(x.rk <= M) & (x.side * x.x0 > g) & (x.adv >= adv)]
        if side != "both": x = x[x.side == (-1 if side == "short" else 1)]
        w = np.full(len(x), 1 / (2 * M)); a = account(x, w, days, 18_500.); r1.append(a.ret); r2.append(account(x, w, days, 18_500., 2.).ret); n.append(a.n.mean() / 2)
    r1, r2 = pd.concat(r1, axis=1, keys=range(5)), pd.concat(r2, axis=1, keys=range(5)); f = lambda q, a, b: (q[a:b].mean() / q[a:b].std() * 252 ** .5).mean(); k = f"{side} {M} {g} {adv/1e6:.0f}"; S[k + "|1"], S[k + "|2"] = r1[1], r2[1]
    rows.append(dict(side=side, M=M, g=g, adv=adv / 1e6, names=round(np.mean(n), 1), bp=round(r1.mean().mean() * 1e4, 1), bp2=round(r2.mean().mean() * 1e4, 1), sr=f(r1, "2015", "2026"), sr2=f(r2, "2015", "2026"), sr_a=f(r1, "2015", "2021"), sr_b=f(r1, "2022", "2026"), sr2_b=f(r2, "2022", "2026")))
t = pd.DataFrame(rows).round(2); t.to_csv(D / "auc3.csv", index=False); pd.DataFrame(S).to_parquet(D / "auc3.parquet")
for s in ("both", "short", "long"): print(s); print(t[t.side == s].sort_values("sr2", ascending=False).head(9).drop(columns="side").to_string(index=False))
print("mean by side", t.groupby("side")[["bp", "bp2", "sr", "sr2", "sr_a", "sr_b", "sr2_b"]].mean().round(2).to_string()); print(t.groupby("adv")[["bp", "bp2", "sr", "sr2", "sr_b"]].mean().round(2).to_string())
