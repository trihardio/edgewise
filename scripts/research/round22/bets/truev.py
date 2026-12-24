"""TruEV index against copper: which hour of the copper price does it use, and how much of the daily change does it explain? truev.py"""
import json, requests, io
from lib import *
MK = R21 / "data/mk"; m = {x["t"]: x for f in glob.glob(f"{MK}/KXTRUEV_*.json") for l in open(f) if l.strip() for x in json.loads(l)["m"]}
x = pd.DataFrame(m.values()); x["x"] = pd.to_numeric(x.x.astype(str).str.replace(",", ""), errors="coerce"); x["d"] = pd.to_datetime(x.e.str.split("-").str[1], format="%y%b%d"); v = x.groupby("d").x.agg(["median", "min", "max", "size"]); print("days", len(v), v.index[0].date(), v.index[-1].date(), "one value a day", bool((v["min"] == v["max"]).all())); v = v["median"].dropna()
f = D / "data/hg_1h.parquet"
if not f.exists():
    A = {}
    for s in ("HG=F", "PL=F", "PA=F", "SI=F"):
        j = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}", params={"interval": "1h", "range": "6mo"}, headers={"User-Agent": "paper-research-reader"}, timeout=30).json()["chart"]["result"][0]; A[s] = pd.Series(j["indicators"]["quote"][0]["close"], index=pd.to_datetime(j["timestamp"], unit="s") + pd.Timedelta(hours=1))
    pd.DataFrame(A).to_parquet(f)
h = pd.read_parquet(f); print("copper hours", len(h), h.index[0], h.index[-1]); y = np.log(v).diff().where(v.index.to_series().diff() == pd.Timedelta(days=1)); print("weekday of the index days", v.index.dayofweek.value_counts().sort_index().to_dict(), "sd of the change %", round(100 * y.std(), 2))
g = h["HG=F"].dropna(); at = lambda t: g.reindex(g.index.union(t)).sort_index().ffill().reindex(t).to_numpy(); print("corr of the daily change with copper's change measured at hour H (UTC) of the same day / slope / residual sd %")
for H in (-10, -7, -4, 0, 2, 4, 6, 8, 10, 12, 14, 16, 17, 18, 19, 20, 21, 22, 23, 24, 26, 28):
    c = pd.Series(np.log(at(v.index + pd.Timedelta(hours=H))), v.index).diff(); k = y.notna() & c.notna(); b = np.polyfit(c[k], y[k], 1); print(f"{H:4d} corr {np.corrcoef(c[k], y[k])[0, 1]:+.3f} slope {b[0]:+.2f} resid {100 * (y[k] - np.polyval(b, c[k])).std():.2f} n {k.sum()}", end=" | " if H % 4 else "\n")
print(); print(pd.DataFrame({"index": v, "chg%": 100 * y, "cu20h": 100 * pd.Series(np.log(at(v.index + pd.Timedelta(hours=20))), v.index).diff(), "cu24h": 100 * pd.Series(np.log(at(v.index + pd.Timedelta(hours=24))), v.index).diff()}).tail(24).round(2).to_string())
