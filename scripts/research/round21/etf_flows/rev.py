"""Were the counts revised, and which funds have died? Archive copies against today's file, on assets (splits do not touch assets)."""
import pandas as pd, numpy as np, glob, os
from pathlib import Path
D = Path(__file__).parent / "data"; now = pd.read_parquet(D / "nav.parquet"); now = now[now.d.dt.day_of_week < 5].set_index(["s", "d"]).aum
def load(f):
    d = pd.read_csv(f, dtype=str); d.columns = [c.strip() for c in d.columns]; c = [k for k in d.columns if "Assets" in k][0]; n = pd.to_numeric
    return pd.DataFrame(dict(s=d["Ticker"].str.strip(), d=pd.to_datetime(d["Date"], format="%m/%d/%Y"), aum=n(d[c].str.replace(",", ""), errors="coerce"), nav=n(d["NAV"].str.replace(",", ""), errors="coerce"))).dropna(subset=["s", "d"])
for f in sorted(glob.glob(str(D / "wb/*.csv"))):
    try: x = load(f)
    except Exception as e: print(os.path.basename(f), "unreadable", type(e).__name__, str(e)[:80]); continue
    x = x[x.d.dt.day_of_week < 5]; m = x.set_index(["s", "d"]).aum; m = m[~m.index.duplicated()]; j = pd.concat([m, now], axis=1, keys=["old", "new"]).dropna(); e = (j.old / j.new - 1).abs(); last = x.d.max(); L = e[e.index.get_level_values(1) == last]
    print(os.path.basename(f), "to", str(last)[:10], "rows", len(j), "differ>0.1%%: %d, >2%%: %d" % ((e > .001).sum(), (e > .02).sum()), "| last day differ", int((L > .001).sum()), "of", len(L), "| gone since:", len(set(x.s) - set(now.index.get_level_values(0))))
    if "all_" in f: g = x[~x.s.isin(set(now.index.get_level_values(0)))]; print("   dead", g.groupby("s").aum.max().div(1e6).round(0).nlargest(25).to_dict()); print("   bad by fund", e[e > .02].groupby(level=0).size().nlargest(6).to_dict(), "by year", e[e > .02].groupby(e[e > .02].index.get_level_values(1).year).size().to_dict()); x.to_parquet(D / (os.path.basename(f)[:-4] + ".parquet"))
