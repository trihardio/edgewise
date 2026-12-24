"""Why did Binance's all-accounts long/short ratio stop moving against the day's price in mid 2025? Same-row price (open interest value / open interest), so the clock cannot matter."""
from sim import *
V = ROOT / "data/cache/round11_positioning/binance_daily"; F = {}
for p in sorted(V.glob("*USDT.parquet")):
    x = pd.read_parquet(p)
    if not F: print(p.name, list(x.columns), len(x), x.day.iloc[0], x.day.iloc[-1])
    x.index = pd.to_datetime(x.day); F[p.stem] = x
g = lambda k: pd.DataFrame({s: x[k] for s, x in F.items() if k in x}).sort_index().astype(float)
ls, tta, ttp, oi, oiv = (g(k) for k in ("ls_last", "tta_last", "ttp_last", "oi_last", "oiv_last")); print("coins", ls.shape[1], ls.index[0], ls.index[-1])
px = np.log(oiv / oi).replace([np.inf, -np.inf], np.nan); r = px.diff(); r = r.where(r.abs() < 1.5); keep = oiv.rolling(30, min_periods=10).median().rank(axis=1, ascending=False) <= 150
dl = {k: np.log(v.where(v > 0)).diff() for k, v in (("ls", ls), ("tta", tta), ("ttp", ttp))}
ic = lambda a, b: a.where(keep).rank(axis=1).corrwith(b.where(keep & a.notna()).rank(axis=1), axis=1)
O = pd.DataFrame({k: ic(v, r) for k, v in dl.items()} | {"ls next day": ic(dl["ls"].shift(-1), r), "ls day before": ic(dl["ls"].shift(1), r)} | {"n": (keep & ls.notna()).sum(axis=1)}); print(O.resample("QS").mean().round(2).to_string())
m = O["ls"]["2025-02":"2025-12"].resample("W").mean().round(2); print("weekly ls", dict(zip(m.index.strftime("%m-%d"), m)))
ts = {}
for s in ("BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "DOGEUSDT", "ADAUSDT", "LINKUSDT", "AVAXUSDT", "1000PEPEUSDT", "SUIUSDT"): ts[s[:-4]] = pd.concat([dl["ls"][s], r[s]], axis=1).groupby(pd.Grouper(freq="QS")).apply(lambda q: q.iloc[:, 0].corr(q.iloc[:, 1], method="spearman"))
print(pd.DataFrame(ts)["2023":].round(2).to_string())
