"""First print of the weekly inspections (archived copies of the Monday report) against today's data set."""
from lib import *
import re
x = pd.read_parquet(D / "insp.parquet"); T = x.groupby(["date", "grain"]).mt.sum().unstack().fillna(0); LB = dict(WHEAT=60, CORN=56, SOYBEANS=60, SORGHUM=56); R = []
for f in sorted((D / "raw/wagr").glob("[12]*.txt")):
    t = f.read_text(errors="ignore"); m = re.search(r"GRAIN\s+(\d\d/\d\d/\d\d+)\s+(\d\d/\d\d/\d\d+)", t)
    if not m: R.append((f.stem, "no table")); continue
    w = [pd.to_datetime(a, format="%m/%d/%Y" if len(a) > 8 else "%m/%d/%y") for a in m.groups()]; met = "METRIC TONS" in t[:900]
    for g, lb in LB.items():
        r = re.search(rf"^{g}\s+([\d,]+)\s+([\d,]+)", t, re.M)
        if not r: continue
        for k in (0, 1):
            v = float(r[k + 1].replace(",", "")) * (1 if met else 1000 * lb / 2204.6226); a = T[g].get(w[k], np.nan); R.append((f.stem[:8], g, w[k], "first" if k == 0 else "second", v, a))
q = pd.DataFrame([r for r in R if len(r) == 6], columns=["seen", "g", "w", "print", "v", "now"]); q = q[(q.v > 20000)]; q["r"] = q.now / q.v; q["yr"] = q.w.dt.year
print("copies read", q.seen.nunique(), [r for r in R if len(r) == 2][:5]); print(q[q.g != "SORGHUM"].groupby("print").r.describe(percentiles=[.05, .25, .5, .75, .95]).round(3).to_string())
print(q[(q["print"] == "first") & (q.g != "SORGHUM")].groupby([q.yr // 5 * 5, "g"]).r.median().unstack().round(3).to_string()); z = q[q["print"] == "first"]; print("log corr", np.log(z.v).corr(np.log(z.now.clip(lower=1))).round(4)); print(z[(z.r - 1).abs() > .15].head(12).to_string())
