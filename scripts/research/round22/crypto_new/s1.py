"""The same facts on Binance's own numbers, December 2021 to October 2026: open interest for the volume and the crowd ratio before Gate's history starts."""
from base import *
P = Pan("2021-11-01"); a = {}; b = {}
for s in P.cols:
    f = ROOT / f"data/cache/round11_positioning/binance_daily/{s}.parquet"
    if f.exists(): y = pd.read_parquet(f, columns=["day", "oiv_last", "ls_last"]).drop_duplicates("day").set_index("day"); y.index = pd.DatetimeIndex(pd.to_datetime(y.index)).tz_localize(None).normalize(); a[s], b[s] = y.oiv_last, y.ls_last
sh = lambda d: pd.DataFrame(d).astype(float).reindex(index=P.idx, columns=P.cols).shift(1); OI, LS = sh(a), sh(b); U = P.uni(100); end = P.idx <= "2026-10-31"
print("coins with a value inside the top 100, by year", pd.Series((U & OI.notna().to_numpy()).sum(1), P.idx).resample("YE").mean().round(0).to_dict())
v = np.log(np.where(P.med1 > 0, P.med1, np.nan)); q7 = pd.DataFrame(P.qv).rolling(7, min_periods=4).mean().shift(1).to_numpy(); F = {"oi_vol": np.log(OI.where(OI > 1e4).rolling(5, min_periods=1).mean()).to_numpy() - v, "oi_vol_week": np.log(OI.where(OI > 1e4)).to_numpy() - np.log(np.where(q7 > 0, q7, np.nan)), "fade_crowd": -np.log(LS.where(LS > 0).rolling(5, min_periods=1).mean()).to_numpy()}
rk = lambda x: (lambda r: (r.sub(r.mean(axis=1), axis=0)).div(r.std(axis=1), axis=0).to_numpy())(pd.DataFrame(np.where(U, x, np.nan)).rank(axis=1)); F["both"] = rk(F["oi_vol"]) + rk(F["fade_crowd"]); F["has_a_value"] = np.where(U, OI.notna().to_numpy().astype(float) + 1e-6 * np.random.default_rng(0).random(OI.shape), np.nan)
for k in ("idx", "ret", "fp", "net"): setattr(P, k, getattr(P, k)[end])
F = {k: x[end] for k, x in F.items()}; o = sweep(P, "gate_facts_on_binance", F, {"100": U[end]}, Hs=(7, 14, 28), a="2021-12-15")
for k in F: y = o[f"{k}|100|fifth|14"]; print(f"{k:14s} net Sharpe by year", {int(a): round(float(st(g)["sh"]), 1) for a, g in y.groupby(y.index.year)})
