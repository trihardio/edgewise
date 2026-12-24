"""Bond clock outside the TLT years: price change of a 10-year bond from yields. US 1962-2002, Japan 1986-, euro area 2004-."""
import numpy as np, pandas as pd, cal, warnings; warnings.filterwarnings("ignore")
R = cal.D.parents[2]
f = pd.read_parquet(R / "round19/us_leverage/data/fred.parquet"); f.index = pd.DatetimeIndex(f.index)
j = pd.read_csv(cal.D / "jgb.csv", skiprows=1); j.index = pd.to_datetime(j.iloc[:, 0], errors="coerce"); j = j[j.index.notna()]; e = pd.read_csv(cal.D / "ecb.csv"); e = pd.Series(e.OBS_VALUE.values, pd.to_datetime(e.TIME_PERIOD))
Y = {"US 10y": f.DGS10, "US 20y": f.DGS20, "US 30y": f.DGS30, "Japan 10y": pd.to_numeric(j["10Y"], errors="coerce"), "Japan 20y": pd.to_numeric(j["20Y"], errors="coerce"), "Japan 30y": pd.to_numeric(j["30Y"], errors="coerce"), "Euro 10y": e}
def ret(y, n):
    y = y.dropna() / 100; y = y[y.index.weekday < 5]; dur = (1 - (1 + y.clip(lower=1e-4)) ** -n) / y.clip(lower=1e-4); return (-(y.diff()) * dur.shift(1) + y.shift(1) / 252).dropna().clip(-.1, .1)
if __name__ == "__main__":
    for k, y in Y.items():
        r = ret(y, int(k.split()[1][:-1])); I = r.index; flat = (r - r.rolling(2).mean()).abs().lt(1e-9).mean(); b = {}
        print(f"\n{k} {I[0].date()} to {I[-1].date()} n {len(I)}")
        for n, m in {"last 3": cal.end(I, "M", 3, 1), "last 5": cal.end(I, "M", 5, 1), "last 7": cal.end(I, "M", 7, 1), "last 10": cal.end(I, "M", 10, 1), "first 5": cal.start(I, "M", 1, 5), "first 7": cal.start(I, "M", 1, 7)}.items():
            o = f"  {n:8s}"
            for a, z in (("1962", "1979"), ("1980", "1989"), ("1990", "2002-06"), ("2002-07", "2012"), ("2013", "2019"), ("2020", "2026")):
                x = r[a:z]; o += f" {a[2:4]}-{z[2:4]}:" + ("   --      " if len(x) < 500 else "{ex:5.2f} ({t:4.1f})".format(**cal.stat(x, m[a:z])))
            print(o)
    r = pd.concat({k: ret(y, int(k.split()[1][:-1])) for k, y in Y.items()}, axis=1); r["TLT"] = cal.rets(cal.load()[0]).TLT; print("\ncorrelation of 5-day returns since 2004\n", r["2004":].rolling(5).sum()[::5].corr()["TLT"].round(2).to_string())
