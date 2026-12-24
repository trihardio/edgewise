"""Market value by coin (Coin Metrics, new here): turnover, open interest against value, and how fast the supply really grows. 2020 to 2026, two days of delay for the value."""
from base import *
from g2 import z as zz
P = Pan("2020-01-01"); x = pd.read_parquet(D / "cap.parquet"); pv = lambda c: x.pivot_table(index="t", columns="coin", values=c, aggfunc="last").astype(float)
C, X = pv("cap"), pv("px"); C = C.where(C > 1e5); S = (C / X.where(X > 0)); lag = lambda d: P.fact(d.shift(1)); lc = lambda d: np.log(d.where(d > 0))
U = {"100": P.uni(100), "200": P.uni(200)}; cap = lag(lc(C)); has = ~np.isnan(cap); print("members with a value, by year", pd.Series((U["100"] & has).sum(1), P.idx).resample("YE").mean().round(0).tolist(), "of", pd.Series(U["100"].sum(1), P.idx).resample("YE").mean().round(0).tolist())
px = pd.DataFrame(np.abs(np.log(P.fact(X.shift(1)) / np.vstack([np.full((2, P.o.shape[1]), np.nan), P.c[:-2]]))), P.idx); k1000 = np.array([c.startswith(("1000", "1M")) for c in P.cols]); print("price gap to Binance over 10% (share of coin days, unscaled names)", (px.loc[:, ~k1000] > .1).sum().sum() / px.loc[:, ~k1000].notna().sum().sum(), "coins mostly wrong", [P.cols[i] for i in np.flatnonzero(~k1000) if (px[i] > .1).mean() > .3][:30])
bad = np.zeros(len(P.cols), bool); 
for i in np.flatnonzero(~k1000): bad[i] = (px[i].dropna() > .1).mean() > .1
print("dropped as another coin of the same name", int(bad.sum())); cap[:, bad] = np.nan
v30 = np.log(np.where(P.med1 > 0, P.med1, np.nan)); F = {"small": -cap, "turnover_low": cap - v30}
G = pd.read_parquet(D / "gate_liq.parquet", columns=["t", "coin", "open_interest_usd"]).pivot_table(index="t", columns="coin", values="open_interest_usd", aggfunc="last"); F["gate_oi_cap_low"] = cap - P.fact(lc(G).rolling(5, min_periods=1).mean())
a = {}
for s in P.cols:
    f = ROOT / f"data/cache/round11_positioning/binance_daily/{s}.parquet"
    if f.exists(): y = pd.read_parquet(f, columns=["day", "oiv_last"]).drop_duplicates("day").set_index("day"); y.index = pd.DatetimeIndex(pd.to_datetime(y.index)).tz_localize(None).normalize(); a[s] = y.oiv_last
OI = pd.DataFrame(a).astype(float).reindex(index=P.idx, columns=P.cols).shift(1); F["binance_oi_cap_low"] = cap - np.log(OI.where(OI > 1e4)).rolling(5, min_periods=1).mean().to_numpy()
ls = lc(S)
for n in (30, 90, 180): g = lag(ls - ls.shift(n)); g[:, bad] = np.nan; F[f"slow_supply{n}"] = -g
F["shrinking_or_flat90"] = -np.abs(np.nan_to_num(-F["slow_supply90"], nan=np.nan))
o = sweep(P, "market_value", F, U, Hs=(7, 14, 28), a="2020-06-01")
for k in F:
    y = o[f"{k}|100|fifth|14"]; print(f"{k:20s} net Sharpe by year", {int(q): round(float(st(g)["sh"]), 1) for q, g in y.groupby(y.index.year)})
pd.DataFrame({k: v for k, v in o.items() if "|fifth|14" in k}).to_parquet(D / "w1.parquet")
