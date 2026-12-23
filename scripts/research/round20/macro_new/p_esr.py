"""Parse the archived export sales pages: week, exports, accumulated, net sales, outstanding, next-year net sales, next-year outstanding."""
import re, net, pandas as pd
o = {}
for f in sorted((net.RAW / "esr").glob("h*.htm")):
    t = f.read_text(errors="ignore"); R = []
    for row in re.findall(r"<tr>\s*(.*?)</tr>", t, re.S):
        c = [re.sub(r"<[^>]+>|&nbsp;|\s", "", x) for x in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if c and re.fullmatch(r"\d\d/\d\d/\d{4}", c[0]): R.append([c[0]] + [float(x.replace(",", "").replace("(", "-").replace(")", "")) if re.search(r"\d", x) else float("nan") for x in (c[1:7] + [""] * 6)[:6]])
    d = pd.DataFrame(R, columns="week exp acc net out nnet nout".split()); d["week"] = pd.to_datetime(d.week); dup = int(d.week.duplicated().sum()); d = d.groupby("week").last(); o[f.stem[1:]] = d
    g = d.index.to_series().diff().dt.days; print(f.stem, re.search(r"Data - (.*?)</title>", t)[1], len(d), str(d.index[0])[:10], str(d.index[-1])[:10], "dup", dup, "gaps", {str(k)[:10]: int(v) for k, v in g[g > 8].items()}, "weekday", d.index.dayofweek.value_counts().to_dict(), "flat", int((d.net.diff() == 0).sum()), "nan", d.isna().sum().sum(), "total Mt a year", {y: round(float(v) / 1e6, 1) for y, v in d.exp.groupby(d.index.year).sum().items() if y in (1995, 2005, 2015, 2024)})
pd.concat(o).to_parquet(net.D / "esr.parquet")
