"""trials.csv: every version tried, one row each (reruns of the same line dropped)."""
from chain2 import *; import re
o = []
for f in ("tries_fixed.csv", "tries.csv"):
    d = pd.read_csv(ME / "data" / f, names="stage tag account from_ cagr sharpe fall mar med_cagr med_sharpe med_fall med_mar med_upi h1 h2".split()); o.append(d.drop_duplicates(["stage", "tag", "account", "from_"], keep="last")[["stage", "tag", "account", "from_", "cagr", "sharpe", "fall", "mar", "med_mar"]])
for b in "LNT":
    for tag, a in (("1", "1e+08"), ("2", "1e+08 2x costs"), ("b", "1e+09")): z = grid(b, tag)["2011":]; o.append(pd.DataFrame([dict(stage=f"voters {b}", tag=c, account=a, from_="2011", cagr=cagr(z[c]), sharpe=st(z[c])["sh"], fall=dd(z[c]), mar=cagr(z[c]) / dd(z[c])) for c in z]))
for f, s in (("ov_1_1e+08.parquet", "joining, first set"), ("ov2_1_1e+08_0.parquet", "joining, second set"), ("ov2_2_1e+08_0.parquet", "joining, second set, 2x costs")):
    p = ME / "data" / f
    if p.exists(): z = pd.read_parquet(p).astype(float)["2011":]; o.append(pd.DataFrame([dict(stage=s, tag=c, account="1e+08", from_="2011", cagr=cagr(z[c]), sharpe=st(z[c])["sh"], fall=dd(z[c]), mar=cagr(z[c]) / dd(z[c])) for c in z]))
rx = re.compile(r"^(.{20,60}?)\s+(-?[\d.]+)% Sh (-?[\d.]+) DD\s+([\d.]+) MAR (-?[\d.]+)")
for p in sorted((ME / "out").glob("*.txt")):
    for l in p.read_text().splitlines():
        k = rx.match(l)
        if k: o.append(pd.DataFrame([dict(stage=p.stem, tag=k[1].strip(), account="see script", from_="", cagr=k[2], sharpe=k[3], fall=k[4], mar=k[5])]))
        elif "episodes" in l and "trades" in l: o.append(pd.DataFrame([dict(stage="rebound", tag=l[:44].strip(), account="1e+08", from_="2008", cagr=re.search(r"cagr\s+(-?[\d.]+)", l)[1], fall=re.search(r"dd\s+([\d.]+)", l)[1])]))
d = pd.concat(o, ignore_index=True).drop_duplicates(["stage", "tag", "account", "from_"]); d["cagr"] = pd.to_numeric(d.cagr).round(2)
for c in ("sharpe", "fall", "mar", "med_mar"): d[c] = pd.to_numeric(d[c]).round(2)
d.to_csv(ME / "trials.csv", index=False); print(len(d), "rows;", "distinct rules or books:", d.drop_duplicates(["stage", "tag"]).shape[0]); print(d.groupby("stage").size().to_dict())
