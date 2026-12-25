"""The non-Nasdaq set of nyse2.py mixes today's NYSE names with vanished ones (UGRO sits there). The same with names listed on NYSE or other exchanges today only: January choice on them, five draws, picks of $1,000 or more."""
import auc5, auc7; from auc5 import *
OTH = set(pd.read_csv(H.parents[1] / "round22/ndx_stocks_in_play/data/otherlisted.txt", sep="|").iloc[:, 0].dropna()); P = pd.read_parquet(D / "nyse_picks.parquet"); print("share of picks that vanished", round(1 - P.sym.isin(OTH).mean(), 3)); P = P[P.sym.isin(OTH)].copy(); P["rk"] = P.groupby(["src", "d", "side"]).rk.rank(method="first").astype(int); auc5.P = auc7.P = P; days = ALL[ALL >= "2015"]; T = []
for i in range(5):
    x, _ = auc7.make(f"own{i}"); x = x[x.w >= 1000 / 37_000]; a, b = (account(x, x.w.to_numpy(), days, 37_000., m).ret for m in (1., 2.)); T.append((a, b)); print(i, st(a), "2x", st(b), yrs(a))
print("five draws Sharpe", round(np.mean([sh(a) for a, _ in T]), 2), "2x", round(np.mean([sh(b) for _, b in T]), 2), "since 2022", round(np.mean([sh(a["2022":]) for a, _ in T]), 2), "a year", round(np.mean([a.mean() * 25200 for a, _ in T]), 1))
