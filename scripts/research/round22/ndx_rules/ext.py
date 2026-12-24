"""Nasdaq companies the SEC 10-K panel lacks (foreign filers mostly): price, value and turnover from the round 19 Yahoo copy, share counts 45 days late. Every one listed on Nasdaq today and worth over 5 bn once, not only those named. -> data/ext.npz"""
from panel import *
import duckdb
c = duckdb.connect(); c.execute("set memory_limit='600MB'; set threads=2"); F = U / "defeatbeta/data/US"; YS = z["YS"].astype(str)
nas = [l.split("|") for l in open(D / "nasdaqlisted.txt", encoding="utf-8")][1:]; nas = [x for x in nas if len(x) > 6 and x[6] != "Y" and x[3] == "N"]; have = set(YS)
S = pd.DataFrame({"symbol": [x[0] for x in nas if x[0] not in have], "nm": [x[1] for x in nas if x[0] not in have]}); c.register("S", S)
s = c.execute(f"select symbol, report_date::date + 45 d, shares_outstanding::double v from '{F}/stock_shares_outstanding.parquet' join S using(symbol) order by 1,2").df()
p = c.execute(f"select symbol, report_date::date d, close::double c, open::double o, volume::double v from '{F}/stock_prices.parquet' join S using(symbol) where report_date>='2009-12-01' order by 1,2").df()
print(len(S), "not in the panel; with prices", p.symbol.nunique(), "last price day", p.d.max()); p["d"] = pd.to_datetime(p.d); s["d"] = pd.to_datetime(s.d); G = dict(list(s.groupby("symbol"))); names, MV, DVx = [], [], []
for y, g in p.groupby("symbol"):
    if y not in G: continue
    a = G[y].drop_duplicates("d", keep="last"); k = np.searchsorted(a.d.values, g.d.values, side="right") - 1; m = np.where(k >= 0, a.v.values[np.maximum(k, 0)], a.v.values[0]) * g.c.values
    if np.nanmax(m) < 5e9: continue
    r = np.full(T, np.nan); q = r.copy(); i = pd.Index(days).get_indexer(g.d.values.astype("datetime64[D]")); ok = i >= 0; r[i[ok]] = m[ok]; q[i[ok]] = pd.Series(g.v.values * g.c.values).rolling(20, min_periods=10).mean().values[ok]; names.append(y); MV.append(r); DVx.append(q)
np.savez(D / "ext.npz", sym=np.array(names), MC=np.array(MV, "f4").T, DV20=np.array(DVx, "f4").T); L = dict(zip(S.symbol, S.nm))
u = np.array(MV); o = np.argsort(-np.nan_to_num(np.nanmax(u, 1))); print(" | ".join(f"{names[i]} {L[names[i]][:18]} {np.nanmax(u[i])/1e9:.0f}bn turn {np.nanmedian(DVx[i])*252/np.nanmedian(u[i]):.2f}" for i in o[:60]))
