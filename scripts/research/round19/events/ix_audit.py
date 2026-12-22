"""Independent earlier window for the same idea: interim accounts that carry an audit or limited review in the exchange's monthly table (2021 on).
Known date: 10th session of the month after the table's month. Split by whether the company also did it in the previous 13 months."""
import glob, pandas as pd, numpy as np, ix
R = ix.ROOT / "scripts/research/round18/idx_new/cache"
def audits():
    a = pd.concat([pd.read_parquet(f)[["code", "fsDate", "fiscalYearEnd", "audit", "month"]] for f in sorted(glob.glob(str(R / "ratio_2*.parquet"))) if f[-14:-8] not in ("202109", "202512")])
    a["fs"] = pd.to_datetime(a.fsDate, errors="coerce"); a = a.dropna(subset=["fs"]); fy = pd.to_datetime(a.fiscalYearEnd, format="%b", errors="coerce").dt.month
    a = a[a.audit.isin(["A", "LR"]) & (a.fs.dt.month != fy)].sort_values("month").drop_duplicates(["code", "fs"]); a["m"] = pd.PeriodIndex(a.month, freq="M") + 1
    a = a[(a.m.dt.start_time - a.fs).dt.days < 200]; a = a.sort_values(["code", "fs"]); p = a.groupby("code").fs.shift(1); a["habit"] = (a.fs - p).dt.days < 400
    return a
if __name__ == "__main__":
    m = ix.load(); D = m["C"].index; a = audits(); ks = (5, 20, 60, 120)
    def day(p, n=9): z = D[(D >= p.start_time) & (D <= p.end_time)]; return z[min(n, len(z) - 1)] + pd.Timedelta(hours=18) if len(z) > n else pd.NaT
    a["t"] = [day(p) for p in a.m]; a = a.dropna(subset=["t"]); print(a.groupby([a.t.dt.year, "habit"]).size().unstack().to_csv(sep=" "))
    for n, q in (("all", a), ("first time", a[~a.habit]), ("habit", a[a.habit]), ("first audit", a[~a.habit & (a.audit == "A")]), ("first review", a[~a.habit & (a.audit == "LR")])):
        s = ix.study(m, q, ks=ks, minval=1e9); ix.show(n, s, ks)
        if n in ("first time", "habit"):
            f = s[s.fill]
            for k in (20, 60): print("   ", k, ((f[f"r{k}"] - f[f"m{k}"]) * 100).groupby(f.d.dt.year).agg(["mean", "median", "count"]).round(1).to_csv(sep=" ").replace("\n", "; "))
