"""Minutes after the EIA release: does the first five-minute reaction, or the surprise against consensus, carry on until the 14:30 settlement?"""
import numpy as np, pandas as pd, net, warnings; warnings.filterwarnings("ignore")
def bars(s):
    d = pd.concat([pd.read_parquet(f, columns=["time", "open", "high", "low", "close", "volume"]) for f in sorted((net.D / "lse").glob(f"{s}_*.parquet"))]); d.index = pd.to_datetime(d.time, utc=True).dt.tz_convert("America/New_York"); return d.sort_index()[["open", "high", "low", "close", "volume"]]
def table(s, name, times):
    """One row a release: consensus surprise and the open price at each listed New York time (the first bar at or after it)."""
    ev = pd.read_parquet(net.D / "events.parquet"); ev = ev[(ev.reg == "US") & ev.name.eq(name) & ev.a.notna()].drop_duplicates("date"); b = bars(s); o = b.open; rows = []
    for r in ev.itertuples():
        d0 = pd.Timestamp(str(r.date)).tz_localize("America/New_York"); rel = pd.Timestamp(r.t).tz_localize("UTC").tz_convert("America/New_York")
        i0 = o.index.searchsorted(pd.Timestamp(f"{d0.date()} 10:30").tz_localize("America/New_York")) - 1; row = dict(pre=b.close.iloc[i0] if i0 >= 0 else np.nan, date=d0.tz_localize(None), a=r.a, c=r.c, p=r.p, fc=r.f, rel=rel.strftime("%H:%M"))
        for t in times:
            day, hm = (0, t) if not t.startswith("+") else (1, t[1:]); w = pd.Timestamp(f"{(d0 + pd.offsets.BDay(day)).date()} {hm}").tz_localize("America/New_York"); i = o.index.searchsorted(w)
            row[t] = o.iloc[i] if i < len(o) and o.index[i] - w <= pd.Timedelta(minutes=10) else np.nan
        rows.append(row)
    return pd.DataFrame(rows).set_index("date").sort_index()
if __name__ == "__main__":
    T = ["09:00", "10:25", "10:30", "10:35", "10:40", "10:45", "11:00", "11:30", "12:00", "13:00", "14:00", "14:25", "+09:00", "+14:25"]
    for s, n in (("NATGAS", "EIA Natural Gas Stocks Change"), ("CRUDEOIL", "EIA Crude Oil Stocks Change")):
        d = table(s, n, T); d.to_parquet(net.D / f"eia_{s}.parquet"); print(pd.crosstab(d.rel, d.index.dayofweek).to_dict("index")); d = d[d.index.dayofweek == (3 if s == "NATGAS" else 2)]; d = d[d.rel.isin(["10:30", "11:30"])]; print(s, len(d), d.index[0].date(), d.index[-1].date(), d.rel.value_counts().to_dict())
        su = -(d.a - d.c); z = (su / np.sqrt((su ** 2).expanding(20).mean().shift(1))).clip(-3, 3); lp = np.log(d[T]); lp0 = np.log(d.pre); rx = lp["10:35"] - lp0; print("corr surprise, reaction", round(z.corr(rx), 2))
        out = []
        for e in ("10:35", "10:40", "11:00"):
            for x in ("11:00", "12:00", "14:25", "+14:25"):
                if x <= e and not x.startswith("+"): continue
                m = lp[x] - lp[e]; pre = lp[e] - lp0
                for k, g in dict(react=np.sign(pre), surprise=np.sign(z), agree=np.where(np.sign(pre) == np.sign(z), np.sign(z), 0), disagree=np.where(np.sign(pre) == -np.sign(z), np.sign(z), 0), big=np.where(pre.abs() > pre.abs().expanding(20).quantile(.7).shift(1), np.sign(pre), 0)).items():
                    y = (m * g)[(np.asarray(g) != 0) & m.notna()]; y = y[y.notna()]
                    out.append([e, x, k, len(y), y.mean() * 1e4, y.mean() / y.std() * np.sqrt(len(y)), y[:"2021"].mean() * 1e4, y["2022":].mean() * 1e4, (y > 0).mean() * 100])
        o = pd.DataFrame(out, columns="in out rule n bp t bp17_21 bp22_26 win".split()).round(1); print(o[(o["in"] != "10:40")].to_string(index=False))
