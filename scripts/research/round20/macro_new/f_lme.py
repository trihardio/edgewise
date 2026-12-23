"""LME cash price, 3-month price and warehouse stock per day, 2008 on, from Westmetall's public tables. One small page a metal a year."""
import re, net, time, pandas as pd
o = {}
for m in "Cu Al Zn Pb Ni Sn".split():
    R = []
    for y in range(2008, 2027):
        t = net.get(f"https://www.westmetall.com/en/markdaten.php?action=table&field=LME_{m}_cash&year={y}", f"lme/{m}_{y}.htm", wait=1).decode("utf8", "ignore")
        for x in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
            c = [re.sub(r"<[^>]+>|\s+", " ", v).strip() for v in re.findall(r"<td[^>]*>(.*?)</td>", x, re.S)]
            if len(c) >= 4 and re.search(r"\d{4}$", c[0]): R.append([pd.to_datetime(c[0], format="%d. %B %Y")] + [float(v.replace(",", "")) if re.search(r"\d", v) else float("nan") for v in c[1:4]])
    d = pd.DataFrame(R, columns=["d", "cash", "m3", "stock"]).drop_duplicates("d").set_index("d").sort_index(); o[m] = d
    print(m, len(d), str(d.index[0])[:10], str(d.index[-1])[:10], "a year", d.groupby(d.index.year).size().to_dict() if m == "Cu" else "", "nan", d.isna().sum().to_dict(), "zero", int((d <= 0).sum().sum()), "same stock as yesterday", round(float((d.stock.diff() == 0).mean()), 3), "biggest move", round(float(d.m3.pct_change().abs().max()), 3), str(d.m3.pct_change().abs().idxmax())[:10], flush=True)
pd.concat(o, axis=1).to_parquet(net.D / "lme.parquet")
