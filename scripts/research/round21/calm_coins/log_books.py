"""Puts the versions of filt, tilt and hedge into trials.csv (once), and prints the last facts for the report."""
import csv
import glob
import re

from lib import *

t = open(HERE / "trials.csv").read()
if not t.startswith("lab_step"):
    rows = []
    for f in ("filt", "tilt", "hedge"):
        book = ""
        for ln in open(HERE / f"data/{f}.txt"):
            if ln.startswith("heavy"):
                continue
            m = re.search(r"^(.*?)\s+sr\s*(-?[\d.]+) cagr\s*(-?[\d.]+) dd\s*([\d.]+) vol\s*([\d.]+).*\| (.*)$", ln)
            k = re.search(r"^\s+(calm longs.*?): sharpe (-?[\d.]+)", ln)
            if m and ln[0] in "FWB":
                book = m[1].strip()
            if m:
                rows.append([f, f"{book} {m[1].strip()}", "2022-01-01", "2026-11-30", m[2], m[3], m[4], m[5], m[6]])
            elif k:
                rows.append([f, f"{book} {k[1]}", "2022-01-01", "2026-11-30", k[2], "", "", "", ""])
    with open(HERE / "trials.csv", "w", newline="") as h:
        h.write("lab_step,version,from,to,sharpe,cagr_pct,max_dd_pct,vol_pct,years\n" + t)
        csv.writer(h).writerows(rows)
    print("added", len(rows))
print("trials", sum(1 for _ in open(HERE / "trials.csv")) - 1)
P = perps()
b = pd.Series(P.c[:, P.btc], P.idx)
on = b > b.rolling(200, min_periods=100).mean()
print("last bull day", on[on].index[-1].date(), "bull days by year", on.groupby(on.index.year).sum().to_dict())
x = pd.read_csv(HERE / "returns_calm_in_bulls.csv", index_col=0, parse_dates=True).ret
print("last day with a return", x[x != 0].index[-1].date(), "days in by year", (x != 0).groupby(x.index.year).sum().to_dict(), "stat", stat(x))
print("btc pairs with bars", sum(len(pd.read_parquet(f, columns=["qv"])) > 0 for f in glob.glob(str(HERE / "data/spotbtc/*.parquet"))))
