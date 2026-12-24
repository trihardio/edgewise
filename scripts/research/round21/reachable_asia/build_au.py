"""ASX zips -> data/au.parquet (code,date,o,h,l,c,v) and a check by year."""
import zipfile, io
from pathlib import Path
import pandas as pd, numpy as np
H = Path(__file__).resolve().parent
L = []; seen = set()
for z in sorted((H / "data/au").glob("*.zip")):
    Z = zipfile.ZipFile(z)
    for n in Z.namelist():
        k = n.split("/")[-1][:8]
        if not n.lower().endswith(".txt") or k in seen: continue
        seen.add(k); L.append(Z.read(n).decode("latin-1").strip())
d = pd.read_csv(io.StringIO("\n".join(L)), header=None, names=["code","date","o","h","l","c","v"], dtype={"code":"category","date":"str","o":"float32","h":"float32","l":"float32","c":"float32","v":"float64"}, on_bad_lines="skip", keep_default_na=False, na_values=[""])
del L; d["date"] = pd.to_datetime(d.date, format="%Y%m%d", errors="coerce"); print("bad dates", int(d.date.isna().sum())); d = d.dropna(); d = d.drop_duplicates(["code","date"]).sort_values(["code","date"])
d.to_parquet(H / "data/au.parquet", index=False)
y = d.date.dt.year; last = d.groupby("code", observed=True).date.max().dt.year.value_counts()
t = pd.DataFrame({"days": d.groupby(y).date.nunique(), "codes": d.groupby(y).code.nunique(), "died": last, "flat%": ((d.h == d.l)).groupby(y).mean() * 100, "zero": ((d.o <= 0) | (d.c <= 0)).groupby(y).sum(), "turn_m": (d.c * d.v).groupby(y).sum() / 1e6, "badhl": ((d.c > d.h * 1.001) | (d.c < d.l * .999)).groupby(y).sum()})
r = d.o / d.groupby("code", observed=True).c.shift(); t["gap>2x"] = (r > 2).groupby(y).sum(); t["gap<.5"] = (r < .5).groupby(y).sum()
print(t.round(1).to_string())
