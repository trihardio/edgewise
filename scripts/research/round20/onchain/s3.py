"""Crypto stocks from chain figures: do miner margin, hash rate, coin volume and stablecoin supply lead miners, Coinbase and Strategy, beyond bitcoin itself?
A chain day d is public before the US open of d+1; positions go open to open. Excess = stock minus its trailing 60-day beta times BTC (perp, 24h price at the same open is taken as the daily close of d)."""
import numpy as np, pandas as pd
from lib import D, log
from sig import load, stable
O, C, V = (pd.read_parquet(D / f"us_{k}.parquet") for k in ("open", "close", "dvol")); print({k: f"{O[k].first_valid_index().date()}..{O[k].last_valid_index().date()}" for k in O if k not in ("SPY", "QQQ")})
b = load("btc"); p = b.PriceUSD; days = O.index
rev = (b.IssTotUSD + b.FeeTotNtv * p); hp = (rev / b.HashRate).rolling(3).mean(); hr = b.HashRate.rolling(7).mean(); l = np.log
s = stable()
F = pd.DataFrame({**{f"hashprice_g{n}": l(hp).diff(n) for n in (7, 14, 30, 90)}, **{f"hashprice_btc_g{n}": l(hp / p).diff(n) for n in (7, 14, 30)}, **{f"hashrate_g{n}": l(hr).diff(n) for n in (14, 30, 90)},
    **{f"feeshare_d{n}": (b.FeeTotNtv / (b.FeeTotNtv + b.IssTotNtv)).rolling(3).mean().diff(n) for n in (7, 30)}, **{f"vol_x{n}": l(b.volume_reported_spot_usd_1d.rolling(7).mean() / b.volume_reported_spot_usd_1d.rolling(n).mean()) for n in (30, 90)},
    **{f"st_g{n}": l(s["all"]).diff(n) for n in (7, 30)}, **{f"usdc_g{n}": l(s.USDC).diff(n) for n in (7, 30)}, **{f"btc_g{n}": l(p).diff(n) for n in (7, 30)}, "adr_x": l(b.AdrActCnt.rolling(7).mean() / b.AdrActCnt.rolling(90).mean()), "mvrv": b.CapMVRVCur})
F.index = F.index + pd.Timedelta("1D"); F = F.reindex(days, method="ffill")                                  # known at the open of this US day
bp = p.copy(); bp.index = bp.index + pd.Timedelta("1D"); bp = bp.reindex(days, method="ffill"); rb = bp.shift(-1) / bp - 1
liq = V.rolling(20).mean().shift(1) > 2e6; R = (O.shift(-1) / O - 1).where(liq); M = [k for k in "MARA RIOT CLSK HUT BITF HIVE WULF CIFR CORZ IREN BTBT CAN SOS GREE SDIG ARBK DGHI BTDR MIGI SLNH".split() if k in R]
bas = {"miners": R[M].mean(axis=1).where(R[M].count(axis=1) >= 2), "COIN": R.COIN, "MSTR": R.MSTR, "CRCL": R.get("CRCL"), "GLXY": R.get("GLXY"), "BTC": rb}; rows = []
for n, x in bas.items():
    if x is None: continue
    x = x["2018":].dropna(); beta = (x.rolling(60).cov(rb) / rb.reindex(x.index).rolling(60).var()).shift(1).clip(0, 3) if n != "BTC" else 0; e = (x - beta * rb).dropna(); o = [n, len(e), f"avg excess {e.mean() * 252 * 100:.0f}%/y"]
    for k in F:
        f = F[k].reindex(e.index); f = (f.rolling(250, min_periods=100).rank(pct=True) - .5); m = f.notna(); hi, lo = e[m & (f > .17)], e[m & (f < -.17)]
        if len(hi) < 60 or len(lo) < 60: continue
        t = (hi.mean() - lo.mean()) / np.sqrt(hi.var() / len(hi) + lo.var() / len(lo)); h = e.index[len(e) // 2]; g = lambda z: (z[z.index < h].mean(), z[z.index >= h].mean())
        rows.append((n, k, round((hi.mean() - lo.mean()) * 252 * 100), round(t, 1), round((g(hi)[0] - g(lo)[0]) * 252 * 100), round((g(hi)[1] - g(lo)[1]) * 252 * 100), round(hi.mean() * 252 * 100), round(lo.mean() * 252 * 100)))
    print(*o)
o = pd.DataFrame(rows, columns="who sig gap_pa t half1 half2 top bottom".split()); print(len(o)); print(o[o.t.abs() > 1.5].sort_values("t").to_string(index=False)); log("crypto stocks state look", [dict(name=f"{x.who}|{x.sig}", note=f"t {x.t}") for x in o.itertuples()])
