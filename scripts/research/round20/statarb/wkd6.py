"""Weekend Snapback: final chain (each month the version with the best Sharpe on earlier months of 2026), luck checks, returns file."""
import wkd5 as w5
from wkd2 import *
d, pk = w5.roll(w5.V); d = d[(d.index >= "2026-07-01") & (d.index < "2026-12-22")]; x = d.to_numpy(); c, s, dd = st(x); print("CHAIN", len(x), "days compounded", round((np.prod(1+x)-1)*100, 1), "% annualised", round(c, 1), "Sharpe", round(s, 2), "dd", round(dd, 1))
pd.DataFrame({"date": d.index.strftime("%Y-%m-%d"), "ret": np.round(x, 8)}).to_csv(HERE/"returns_weekend_snapback.csv", index=False)
trades = pd.concat([w5.V[k][1][lambda q: q.w.dt.month == m] for m, k in zip(range(7, 13), pk)]); g = trades.groupby("w").r.agg(["size", "sum"])/[1, 10]; rng = np.random.default_rng(0); sg = rng.choice([-1, 1], (20000, len(g))); print("trades", len(trades), "win", round((trades.r > 0).mean()*100), "% mean", round(trades.r.mean()*1e4), "bp; weekends", len(g), "won", int((g["sum"] > 0).sum()), "; coin-flip direction per weekend does as well in", round(((sg*g["sum"].to_numpy()).sum(1) >= g["sum"].sum()).mean()*100, 1), "% of draws")
o = P_ = w5.P["o"]; liq = (w5.P["qv"].rolling(96).mean()*24 > 5e5).iloc[::24]; r = o.iloc[::24].pct_change().clip(-.4, .4).where(liq.shift(1)).mean(1); r = r[(r.index >= "2026-07-01") & (r.index < "2026-12-22")]; print("all stock perps held:", round((np.prod(1+r)-1)*100, 1), "% Sharpe", round(st(r.to_numpy())[1], 2), "correlation", round(np.corrcoef(r.reindex(d.index).fillna(0), d)[0, 1], 2))

for sh in (-4, -2, -1, 1, 3): D2, R2 = sim(w5.P, w5.ix+pd.Timedelta(hours=-sh), .03, "dev", 56-sh, h1=43); line(f"anchor {1+sh:+d}h", D2, R2)
