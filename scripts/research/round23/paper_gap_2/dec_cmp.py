"""The live rule's December against the reviewer's own December, day by day, where his file reaches it."""
import env, sys, pandas as pd, accounts as ac
X = pd.read_csv(env.HERE / "december_daily.csv", index_col=0, parse_dates=True); R = ac.load(); RULE = {v[0]: k for k, v in ac.A.items()}
for n in X:
    if n not in RULE: continue
    r = R[RULE[n]]["2026-12-01":]
    if len(r) < 5: print(n, "his file ends", R[RULE[n]].index[-1].date()); continue
    y = pd.concat([X[n], r], axis=1, keys=["live", "file"]).dropna()
    print(n, len(y), "days, likeness %.2f" % y.corr().iloc[0, 1], "live %.2f%% file %.2f%%" % tuple(100 * ((1 + y).prod() - 1)), "swing", (100 * y.std()).round(2).to_dict(), "lag+1 %.2f lag-1 %.2f" % (y.live.corr(y.file.shift(1)), y.live.corr(y.file.shift(-1))))
    if n in sys.argv[1:]: print((100 * y).round(2).T.to_csv(sep=" ", header=False))
