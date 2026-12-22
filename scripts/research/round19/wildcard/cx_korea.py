"""Korean crowd facts per coin (Upbit KRW against Binance perp), tested with real costs; sign picked each year from earlier years."""
import sys, warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
import numpy as np, pandas as pd, yh, re
sys.path.insert(0, str(yh.H.parents[1] / "flowbook"))
from lib import Panel, fifths, hold, pnl, stat, base, pct
P = Panel(); u = P.uni(200, 2e6); B = pnl(P, base(P)); c, q = {}, {}
m = {re.sub(r"^(1000000|1000|1M)", "", k.split(":")[1][:-4]): k for k in P.cols}
for f in (yh.H / "upbit").glob("*.parquet"):
    s = f.stem[4:]
    if s in m: d = pd.read_parquet(f).set_index("date"); d.index = d.index.tz_localize("UTC"); c[m[s]], q[m[s]] = d.c, d.qv
c, q = (pd.DataFrame(x).reindex(index=P.idx, columns=P.cols).astype(float) for x in (c, q)); btc = "binance:BTCUSDT"
mult = pd.Series({k: 1e6 if k.startswith("binance:1000000") else 1e3 if k.startswith("binance:1000") else 1. for k in P.cols})
krw = c[btc] / P.c[btc]; prem = (c * mult).div(krw, axis=0) / P.c - 1; prem = prem.where(prem.abs() < .3); usd = q.div(krw, axis=0)
on = c.notna().rolling(30).sum() >= 30; sh = np.log(usd.rolling(7).sum() / P.qv.rolling(7).sum()).where(on); print("coins on Upbit in universe by year", (u & on).sum(axis=1).groupby(P.idx.year).mean().round().to_dict(), "median |prem|", float(prem[u].abs().stack().median()))
F = dict(share=sh, d_share=sh - sh.shift(28), d_share7=sh - sh.shift(7), prem1=prem, prem7=prem.rolling(7).mean(), prem_dev=prem - prem.rolling(30).mean(), spike=np.log(usd / usd.rolling(30).median().shift(1)), spike_rel=np.log(usd / usd.rolling(30).median().shift(1)) - np.log(P.qv / P.qv.rolling(30).median().shift(1)))
F = {k: v.where(on) for k, v in F.items()}; F["notlisted"] = (~on).astype(float) + 1e-6 * np.random.default_rng(0).random(on.shape)
rows = []
for top in (80, 200):
    u = P.uni(top)
    for k, x in F.items():
        for H in (1, 7, 14):
            T = hold(fifths(P, x.where(u)), H); y = pd.DataFrame({"p": pnl(P, T), "m": pnl(P, -T)}); y = y[y.index >= "2020-09-01"]; ch = []
            for yr in range(2022, 2027): h = y[y.index.year < yr]; b = "p" if h.p.mean() > h.m.mean() else "m"; ch.append(y.loc[y.index.year == yr, b])
            z = pd.concat(ch); st = stat(z); g = pnl(P, T, 0); g = g[g.index >= "2020-09-01"]
            rows.append((top, k, H, round(stat(g)["sr"], 2), round(st["sr"], 2), round(st["cagr"], 1), round(st["dd"], 1), " ".join(f"{100 * ((1 + v).prod() - 1):+.0f}" for _, v in z.groupby(z.index.year)), round(np.corrcoef(z, B.reindex(z.index))[0, 1], 2)))
d = pd.DataFrame(rows, columns="top fact H gross_sr chain_sr cagr dd y22_26 corr".split()); d.to_csv(yh.H / "korea.csv", index=False); print(d.sort_values("chain_sr").tail(14).to_string(index=False)); print(d.groupby("fact").chain_sr.mean().round(2).to_dict())
