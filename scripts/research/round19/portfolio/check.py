from acct import *
import yfinance as yf
R = load(); R.attrs = {}
# 1. weights do not move when later data is changed  2. a one-sleeve account equals the sleeve  3. saved accounts rebuild
for a, (menu, f, cap) in ACC.items():
    for y in (2022, 2024, 2026):
        Z = R.copy(); Z.loc[f"{y}-01-01":] = 9.; assert np.allclose(weights(R, y, menu, f, cap=cap)[0], weights(Z, y, menu, f, cap=cap)[0])
one = dict(cr=1., id=1., us=1.); x = chain2(R, ["rotcore"], 1, cap=one)[0]; assert np.allclose(x, R["2022":END].rotcore.fillna(0), atol=1e-9)
x = chain2(R, ["leaders"], 1, cap=one)[0]; assert np.allclose(x, R["2022":END].leaders.fillna(0), atol=1e-9)
w, m = weights(R, 2027, CORE); p = pots(R["2022":END], w, m); assert abs(m.sum() - 1) < 1e-9 and np.allclose(p @ m, R["2022":END][w.index].fillna(0) @ w)
b = boot(R, w, m, "tested", fail=False); print("bootstrap median vs history", b["yr"], stat(R["2022":END][w.index].fillna(0) @ w)["yr"])
print("checks pass")
px = yf.download(["SPY", "BTC-USD", "^JKSE"], start="2021-12-30", end="2026-12-01", auto_adjust=True, progress=False)["Close"]; px.index = pd.DatetimeIndex(px.index).tz_localize(None); q = px.ffill().pct_change()["2022":END]; q["^JKSE"] = (1 + q["^JKSE"]) * (1 + fx().pct_change().reindex(q.index)) - 1
q["mix"] = q.mean(axis=1)
for c in q: print(c, {k: round(float(v), 2) for k, v in stat(q[c].fillna(0)).items()})
for a in ACC:
    r = pd.read_csv(H / f"returns_{a}.csv", index_col=0, parse_dates=True).ret; k = r.std() / q.mix.std(); z = pd.concat([r, q[["SPY", "BTC-USD", "^JKSE"]].reindex(r.index).fillna(0)], axis=1).rolling(5).sum().dropna().iloc[::5]
    X = np.column_stack([np.ones(len(z)), z.iloc[:, 1:]]); be, *_ = np.linalg.lstsq(X, z.ret, rcond=None); e = z.ret - X @ be; se = (e.var() * np.linalg.inv(X.T @ X)[0, 0]) ** .5
    print(a, "| buy-and-hold mix at the same volatility", round(stat(q.mix.fillna(0) * k)["yr"], 1), "| yearly return beyond SPY, BTC, IHSG %.1f%% (t %.1f), betas" % (be[0] * 7300, be[0] / se), be[1:].round(2))
    print("   equal units instead of equal risk:", {k: v for k, v in summ(chain2(R, ACC[a][0], ACC[a][1], "Q", cap=ACC[a][2])[0]).items() if k in ("yr", "sr", "dd")}, "| months red", round(float((((1 + r).groupby([r.index.year, r.index.month]).prod() - 1) < 0).mean()), 2))
