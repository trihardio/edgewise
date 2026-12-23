"""Rupiah against the dollar: hold rupiah (earning the BI rate) or dollars (earning the Fed rate)? Known facts only: rate gap, central bank moves, inflation, trade balance, reserves, export prices, dollar trend."""
from t_fx3 import *
from t_tot import tot
i = "IDR"; r = R[i].dropna(); r = r["2006":]; s = np.log(S[i]); ev = pd.read_parquet(net.D / "events.parquet")
def cal(nm, col="a"): q = ev[(ev.reg == "ID") & (ev.name == nm)]; return pd.Series(q[col].to_numpy(float), q.t.dt.normalize().to_numpy()).groupby(level=0).last()
names = ev[ev.reg == "ID"].name.value_counts(); print(names.head(16).to_dict())
def known(x): return x.reindex(days.union(x.index)).ffill(limit=45).reindex(days)
usd = np.log(S[["EUR", "JPY", "GBP", "AUD", "KRW", "SGD"] if "SGD" in S else ["EUR", "JPY", "GBP", "AUD", "KRW"]]).mean(axis=1); asia = np.log(S[["KRW", "INR", "MYR", "THB", "PHP"]]).mean(axis=1)
z = lambda x: (x / x.abs().rolling(750, min_periods=250).mean()).clip(-2, 2); X = {"always rupiah": pd.Series(1.0, days)}
X["rate gap above its 3y mean"] = z(T["carry"][i] - T["carry"][i].rolling(750, min_periods=250).mean()); X["gap change 12m"] = z(T["hike252"][i]); X["gap change 3m"] = z(T["hike63"][i]); X["real rate gap"] = z(T["real"][i] - T["real"][i].rolling(750, min_periods=250).mean())
X["dollar falling 3m"] = z(usd.diff(63)); X["Asian currencies rising 1m"] = z(asia.diff(21)); X["Asia 1m less rupiah 1m"] = z(asia.diff(21) - s.diff(21)); X["rupiah trend 3m"] = z(s.diff(63)); X["rupiah trend 12m"] = z(s.diff(252)); X["export prices 3m"] = z(tot[i].diff(63)); X["export prices 12m"] = z(tot[i].diff(252))
for n in ("Balance of Trade", "Foreign Exchange Reserves", "Inflation Rate YoY"):
    if n in names: c = cal(n); X[f"{n} change"] = z(known(c.diff(3)) * (-1 if "Infl" in n else 1))
rows = []
for k, f in X.items():
    f = f.reindex(days); wk = pd.Series(np.arange(len(days)) % 5 == 0, days); h = f.where(wk).ffill(limit=5); y = (h.shift(2) * R[i]).reindex(r.index) - (h.shift(2).diff().abs() * .0008).reindex(r.index); y = y[y.first_valid_index():]; B.log("idr", k, y); hold = (h > 0).astype(float).shift(2).reindex(r.index); ln = hold * r - hold.diff().abs() * .0008
    rows.append((k, B.sr(y), B.sr(y[:"2012"]), B.sr(y["2013":"2019"]), B.sr(y["2020":]), ln.mean() * 25200, B.sr(ln)))
print("spot rupiah per year %", round(spotr[i]["2006":].mean() * 25200, 1), "rate gap %", round(T["carry"][i]["2006":].mean() * 100, 1)); print(pd.DataFrame(rows, columns="signal SR 06-12 13-19 20-26 longOnly%yr longOnlySR".split()).round(2).to_string(index=False))
