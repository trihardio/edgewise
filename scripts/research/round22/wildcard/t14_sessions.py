"""Is the empty day session of small companies real? Funds back to their first day, and Russell futures at the prices of 9:30 and 16:00 New York."""
from t07_cover import *
def oc(s):
    r = json.load(open(D / f"yh_{s}.json"))["chart"]["result"][0]; ix = pd.to_datetime(r["timestamp"], unit="s").normalize(); q = r["indicators"]["quote"][0]; x = pd.DataFrame({"o": q["open"], "c": q["close"], "a": r["indicators"]["adjclose"][0]["adjclose"]}, ix, dtype=float).dropna(); return x[~x.index.duplicated(keep="last")]
tt = lambda s: s.mean() / s.std() * len(s) ** .5
P = (("1999", "2009"), ("2010", "2017"), ("2018", "2021"), ("2022", "2026"))
for s in ("IWM", "IJR", "MDY", "IWC", "IWO", "XBI", "KRE", "SPY", "QQQ"):
    x = oc(s); r = x.a.pct_change(); d = x.c / x.o - 1; n = (1 + r) / (1 + d) - 1; z = pd.DataFrame({"d": d, "n": n}).dropna(); same = (x.o == x.c.shift()).groupby(x.index.year).mean()
    print(f"{s} from {z.index[0].date()} | " + " | ".join(f"{a[2:]}-{b[2:]}: day {z.d[a:b].mean()*1e4:+.1f} (t {tt(z.d[a:b]):.1f}) night {z.n[a:b].mean()*1e4:+.1f} (t {tt(z.n[a:b]):.1f})" for a, b in P if len(z[a:b]) > 200) + f" | open = last close on {same.max():.0%} of days in the worst year ({same.idxmax()})", flush=True)
o = []
for y in range(2017, 2027):
    x = pd.read_parquet(R2 / f"nq_day/data/RTY_5m_{y}.parquet"); tc = [c for c in x.columns if c in ("time", "t", "ts")]; t = pd.to_datetime(x[tc[0]] if tc else x.index, utc=True); x.index = pd.DatetimeIndex(t).tz_convert("America/New_York"); o.append(x[["open", "close"]])
x = pd.concat(o).sort_index(); a = x.open.at_time("09:30"); b = x.open.at_time("16:00"); e = x.close.at_time("15:55"); a.index, b.index, e.index = a.index.normalize().tz_localize(None), b.index.normalize().tz_localize(None), e.index.normalize().tz_localize(None); f = (e / a - 1).dropna(); w = oc("IWM"); g = (w.c / w.o - 1)
z = pd.concat([f, g], axis=1, keys=["fut", "iwm"]).dropna(); print("RTY futures day session", len(z), "days, bp a day", (z.fut.groupby(z.index.year).mean() * 1e4).round(1).to_dict(), "\nIWM same days", (z.iwm.groupby(z.index.year).mean() * 1e4).round(1).to_dict(), "\nmean", (z.mean() * 1e4).round(2).to_dict(), "corr", round(z.corr().iloc[0, 1], 4)); f.rename("ret").to_csv(D / "rty_day.csv")
