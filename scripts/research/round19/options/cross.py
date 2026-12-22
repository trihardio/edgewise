"""Fresh-market check of the regime rule with Cboe volatility indexes (REAL index quotes, MODELLED straddles: Black-76 at 0.93 x index,
2% of premium cost a side). Weekly tranches of 21-trading-day at-the-money straddles held to expiry."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, yfinance as yf
from pathlib import Path
H = Path(__file__).resolve().parent; M = dict(VIX="SPY", VXN="QQQ", RVX="IWM", VXD="DIA", GVZ="GLD", OVX="USO", VXEEM="EEM", VXAPL="AAPL", VXGOG="GOOGL", VXAZN="AMZN", VXIBM="IBM", VXGS="GS", EVZ="FXE", VXSLV="SLV", VXEWZ="EWZ", VXFXI="FXI", VXEFA="EFA", VXGDX="GDX", VXXLE="XLE")
R = []
for v, t in M.items():
    f = H / f"data/cboe/{v}.csv"
    if not f.exists(): continue
    d = pd.read_csv(f); d.index = pd.to_datetime(d.iloc[:, 0]); iv = pd.to_numeric(d.iloc[:, -1], errors="coerce"); iv = iv[iv > 0]
    p = yf.download(t, start="1993-01-01", auto_adjust=True, progress=False)["Close"].iloc[:, 0]; x = pd.concat([p.rename("p"), iv.rename("v")], axis=1).dropna()
    x["pct"] = (x.v.rolling(252, min_periods=126).rank(pct=True) + x.v.rolling(126, min_periods=126).rank(pct=True)) / 2; ret = np.abs(x.p.shift(-22) / x.p.shift(-1) - 1); prem = .7979 * x.v * .93 / 100 * (21 / 252) ** .5
    x["long"] = (ret - prem * 1.02) * 100; x["short"] = (prem * .98 - ret) * 100; x = x.dropna().iloc[::5]; lo, hi = x[x.pct < .5], x[x.pct >= .5]
    f2 = lambda s: (round(s.mean(), 2), round(s.mean() / s.std() * (len(s) / 4.2) ** .5, 1)); R.append((v, t, x.index[0].year, x.index[-1].year, len(x), *f2(lo.long), *f2(hi.long), *f2(hi.short), round((lo.long + 0).mean() - hi.long.mean(), 2)))
R = pd.DataFrame(R, columns="iv und y0 y1 n lo_long t hi_long t2 hi_short t3 diff".split()); print(R.to_string(index=False)); print("lo long > hi long in", (R["diff"] > 0).sum(), "of", len(R))
