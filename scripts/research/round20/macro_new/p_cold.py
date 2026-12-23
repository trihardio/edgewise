"""USDA cold storage texts to a table: report month, release date, stocks now, a month ago and a year ago as printed that day (1,000 pounds)."""
import json, re, net, pandas as pd
MON = "January February March April May June July August September October November December".split(); REL = pd.DatetimeIndex(json.load(open(net.D / "esmis_cold.json"))["dates"])
num = lambda s: [float(x.replace(",", "")) for x in re.findall(r"(?<![\w/])\d[\d,]*(?![\w/])", s)]
def one(t):
    m = re.search(r"United\s+States[,:]?\s+(" + "|".join(MON) + r")\s+(?:\d{1,2},\s*)?(\d{4})", t[2500:] if len(t) > 9000 else t)
    if not m: return None
    e = pd.Timestamp(int(m[2]), MON.index(m[1]) + 1, 1) + pd.offsets.MonthEnd(0); o = {}; top = sub = ""
    a = t.find("Commodity", 2500); body = t[a:]
    for l in body.splitlines():
        if ":" not in l and "|" not in l: continue
        p = re.split(r"[:|]", l, maxsplit=1); lab = re.sub(r"\.{2,}|\d/|/\d", "", p[0]).strip().lower(); v = num(p[1])
        if not lab: continue
        if len(v) < 3:
            if re.search(r"^(frozen )?(pork|beef|chicken|turkeys?|poultry|fruit|eggs|vegetables|other|canned)|natural cheese|^meat|juice|^frozen (eggs|fruit|poultry)|^nuts|^dairy|^eggs", lab): sub = lab
            continue
        tot = lab.startswith("total"); key = None
        if lab.startswith("butter") : key = "butter"
        elif lab.startswith("total natural cheese") or (tot and "natural cheese" in sub): key = "cheese"
        elif lab.startswith("american"): key = "american"
        elif lab.startswith("orange juice"): key = "oj"; v = [x for x in num(re.sub(r"\d/", "", p[1])) if x > 100]
        elif lab.startswith("bellies"): key = "bellies"
        elif re.match(r"total (frozen )?pork", lab) or (tot and "pork" in sub and len(lab) < 8): key = "pork"
        elif re.match(r"total (frozen )?beef", lab) or (tot and "beef" in sub and len(lab) < 8): key = "beef"
        elif re.match(r"total (frozen )?chicken", lab) or (tot and "chicken" in sub and len(lab) < 8): key = "chicken"
        elif re.match(r"total (frozen )?turkey", lab) or (tot and "turkey" in sub and len(lab) < 8): key = "turkey"
        elif re.match(r"total (frozen )?eggs", lab) or (tot and "egg" in sub and len(lab) < 8): key = "eggs"
        elif re.match(r"hams, total|total hams", lab): key = "hams"
        if key and key not in o: o[key] = v[:3]
    r = REL[(REL > e) & (REL <= e + pd.Timedelta(days=75))]; return dict(month=e, rel=r[0] if len(r) else pd.NaT, **{f"{k}_{q}": x for k, v in o.items() for q, x in zip(("ya", "ma", "now"), v)})
R = []
for f in sorted((net.RAW / "cold").glob("*.txt")):
    d = one(f.read_text(errors="ignore"))
    if d is None: print("unread", f.name); continue
    R.append({**d, "file": f.name})
d = pd.DataFrame(R).sort_values(["month", "file"]); print(len(d), "same month twice", int(d.month.duplicated().sum())); d = d.drop_duplicates("month", keep="first").set_index("month"); full = pd.date_range(d.index[0], d.index[-1], freq="ME"); print("months", len(d), "of", len(full), "missing", [str(x)[:7] for x in full.difference(d.index)]); d.to_parquet(net.D / "cold.parquet")
for k in sorted({c.rsplit("_", 1)[0] for c in d if c.endswith("_now")}):
    n, m, y = d[f"{k}_now"], d[f"{k}_ma"], d[f"{k}_ya"]; print(k, "values", int(n.notna().sum()), "by era", [int(n[a:b].notna().sum()) for a, b in (("1995", "2004"), ("2005", "2014"), ("2015", "2026"))], "last month as printed next time, median gap", round(float((m / n.shift(1) - 1).abs().median()), 4), "over 10%", int(((m / n.shift(1) - 1).abs() > .1).sum()), "year ago over 10%", int(((y / n.shift(12) - 1).abs() > .1).sum()), "last", n.dropna().iloc[-1])
