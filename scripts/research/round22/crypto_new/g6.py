"""Before Gate's history: longs or shorts squeezed out, guessed from Binance open interest (falling OI in a falling or rising day)."""
from g2 import *

P = Pan("2021-01-01"); fr = {}
for s in P.cols:
    p = ROOT / f"data/cache/round11_positioning/binance_daily/{s}.parquet"
    if p.exists():
        y = pd.read_parquet(p, columns=["day", "oi_last"]).drop_duplicates("day"); fr[s] = pd.Series(y.oi_last.to_numpy(float), pd.DatetimeIndex(pd.to_datetime(y.day)).tz_localize(None).normalize())
OI = pd.DataFrame(fr); OI = OI.reindex(index=P.idx, columns=P.cols); d = np.log(OI.where(OI > 0)).diff().clip(-.7, .7)
r = pd.DataFrame(P.c, P.idx, P.cols).pct_change(fill_method=None); sg = np.sign(r)
net = (d.clip(upper=0) * sg)                    # OI down on a down day = +: longs left; on an up day = -: shorts left
grow = (d.clip(lower=0) * sg)                   # OI up on an up day = +: new longs in; on a down day = new shorts
LQ = ((L - S) / O.rolling(7, min_periods=1).mean().where(lambda v: v > 1e4)).reindex(columns=P.coin); LQ.columns = P.cols; U = P.uni(100)
F = {}
for n in (3, 7, 14, 30):
    A = net.rolling(n, min_periods=n // 2).sum(); F[f"flush{n}"] = -A.shift(1).to_numpy(); F[f"grow{n}"] = grow.rolling(n, min_periods=n // 2).sum().shift(1).to_numpy(); F[f"oichg{n}"] = d.rolling(n, min_periods=n // 2).sum().shift(1).to_numpy()
    B = LQ.rolling(n, min_periods=1).sum(); print(n, "rank corr with Gate", round(np.nanmean([A.iloc[t][U[t]].corr(B.reindex(P.idx).iloc[t][U[t]], method="spearman") for t in range(1100, 2170, 15)]), 2))
sweep(P, "flush_proxy_oi", F, {"100": U}, Hs=(3, 7, 14, 28), a="2021-02-15")
line(P, sleeves(F["flush14"], U, 14), "flush14 hold 14", "2021-02-15"); line(P, sleeves(F["flush30"], U, 14), "flush30 hold 14", "2021-02-15")
