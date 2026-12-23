"""ETF flows from DefiLlama (etfs.llama.fi/flows: BTC, ETH, SOL funds, US dollars, posted within hours of the US close). Where in the next day does the drift sit, on which coins, and does it hold for each fund family?"""
import json, numpy as np, pandas as pd
from lib import D, H, st, yr, log
T = H.parents[1] / "round19/trend/data"; j = json.load(open(D / "etf_flows_20261223_0354utc.json")); F = pd.DataFrame(j); F["day"] = pd.to_datetime(F.day).dt.tz_localize(None).astype("datetime64[ns]"); F = F.pivot(index="day", columns="gecko_id", values="total_flow_usd") / 1e6; F.columns = [{"bitcoin": "btc", "ethereum": "eth", "solana": "sol", "hyperliquid": "hype"}[c] for c in F]
print("days", len(F), F.index[0].date(), F.index[-1].date(), "weekend rows", int((F.index.day_of_week > 4).sum()), "zeros by year", {c: (F[c] == 0).groupby(F.index.year).sum().to_dict() for c in ("btc", "eth", "sol")}, "gaps over 4 days", int((F.index.to_series().diff().dt.days > 4).sum())); bg = pd.Series({pd.Timestamp(x["d"]): float(x["etfFlow"] or 0) for x in json.load(open(D / "bg_etf.json"))}); print("corr with BGeometrics same day", round(float(F.btc.corr(bg)), 2), "next", round(float(F.btc.corr(bg.shift(-1))), 2), "| own autocorrelation", round(F.btc.autocorr(), 2), round(F.eth.dropna().autocorr(), 2), "| BTC v ETH flow", round(F.btc.corr(F.eth), 2))
c = [f"binance:{k}USDT" for k in "BTC ETH SOL XRP DOGE BNB ADA AVAX LINK LTC SUI AAVE UNI NEAR DOT BCH FIL ARB OP INJ".split()]; o, fu = (pd.read_parquet(T / f"p4_{n}.parquet", columns=c).astype(float).set_axis([k[8:-4].lower() for k in c], axis=1) for n in ("open", "fund"))
for x in (o, fu): x.index = x.index.tz_localize(None).astype("datetime64[ns]")
o = o["2024":]; fu = fu["2024":]; us = F.index[F.index < "2026-11-29"]; cf = fu.cumsum().shift(1); pc = lambda s: s.rolling(120, min_periods=40).rank(pct=True) - .5; rows = []; half = us[len(us) // 2]  # noqa: E731
def ret(a, h, n): t0 = us + pd.Timedelta(days=1, hours=h); t1 = t0 + pd.Timedelta(hours=n); return pd.Series(o[a].reindex(t1).to_numpy() / o[a].reindex(t0).to_numpy() - 1 - (cf[a].reindex(t1).to_numpy() - cf[a].reindex(t0).to_numpy()), us)
def tt(z, r):
    m = z.notna() & r.notna(); u, d = r[m & (z > 0)], r[m & (z <= 0)]
    if len(u) < 5 or len(d) < 5: return np.nan, np.nan, np.nan, np.nan
    return (u.mean() - d.mean()) * 1e4, (u.mean() - d.mean()) / np.sqrt(u.var() / len(u) + d.var() / len(d)), u.mean() * 1e4, d.mean() * 1e4
S = {"BTC flow rank": pc(F.btc), "BTC flow>0": F.btc, "ETH flow rank": pc(F.eth), "ETH flow>0": F.eth, "SOL flow>0": F.sol.where(F.sol != 0), "BTC+ETH rank": pc(F.btc + F.eth.fillna(0)), "BTC flow beyond yesterday": pc(F.btc - F.btc.rolling(5).mean().shift(1))}; S = {k: v.reindex(us) for k, v in S.items()}
print("4-hour buckets after midnight UTC, up days minus down days in bp (t):")
for k in ("BTC flow rank", "BTC flow>0", "ETH flow rank"):
    for a in ("eth", "btc", "sol"): print(f"  {k:14s} {a}", " ".join("%dh %+.0f(%.1f)" % (h, *tt(S[k], ret(a, h, 4))[:2]) for h in range(0, 48, 4)))
for k, s in S.items():
    out = []
    for a in ("eth", "btc", "sol"):
        for h in (4, 8): g = ret(a, h, 24); x = tt(s, g); y1, y2 = tt(s[:half], g[:half])[0], tt(s[half:], g[half:])[0]; out.append(f"{a}{h} {x[0]:+.0f}bp t{x[1]:+.1f} [{x[2]:+.0f}/{x[3]:+.0f}] ({y1:+.0f},{y2:+.0f})"); rows.append(dict(name=f"{k}|{a}|{h}h", note=f"t {x[1]:.1f}"))
    print(f"{k:26s}", " ".join(out))
x = {a: tt(S["BTC flow rank"], ret(a, 8, 24)) for a in o}; print("BTC flow rank, 8h entry, 24h, every coin: ", " ".join(f"{a} {v[0]:+.0f}(t{v[1]:.1f})" for a, v in x.items())); rows += [dict(name=f"BTC flow rank|{a}|8h all coins", note=f"t {v[1]:.1f}") for a, v in x.items()]
E8 = ret("eth", 8, 24); q = pd.qcut(F.btc.reindex(us), 5, labels=False); print("ETH next 24h by fifth of BTC flow (bp):", (E8.groupby(q).mean() * 1e4).round(0).to_dict(), "BTC:", (ret("btc", 8, 24).groupby(q).mean() * 1e4).round(0).to_dict()); w = pd.Series(us.day_of_week, us); z = np.sign(S["BTC flow rank"]); print("ETH signed return by flow weekday (bp):", ((z * E8).groupby(w).mean() * 1e4).round(0).to_dict()); p5 = np.log(o.eth[o.index.hour == 0]).diff().reindex(us + pd.Timedelta("1D")).set_axis(us); X = np.c_[np.ones(len(us)), z.fillna(0), np.sign(p5).fillna(0), pd.Series(p5).fillna(0) * 10]; m = E8.notna() & S["BTC flow rank"].notna(); b, *_ = np.linalg.lstsq(X[m], E8[m], rcond=None); e = E8[m] - X[m] @ b; se = np.sqrt(np.diag(np.linalg.inv(X[m].T @ X[m])) * e.var()); print("regression ETH 24h: flow sign %.0fbp t %.1f, ETH same-day sign %.0fbp t %.1f" % (b[1] * 1e4, b[1] / se[1], b[2] * 1e4, b[2] / se[2])); log("etf flows llama look", rows)
