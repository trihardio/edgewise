"""USDA Cattle on Feed as printed (1995 on): fewer cattle placed or on feed than a year ago, long cattle."""
import json, re, numpy as np, pandas as pd, base as B, net
REL = pd.DatetimeIndex(json.load(open(net.D / "esmis_cof.json"))["dates"]); R = {}
for f in sorted((net.RAW / "cof").glob("*.txt")):
    t = f.read_text(errors="ignore"); m = re.search(r"(\d\d)-(\d\d)-(\d{4})\.txt$", f.name); c = re.search(r"cofd(\d\d)(\d\d)\.txt$", f.name); d = pd.Timestamp(int(m[3]), int(m[1]), int(m[2])) if m else None
    if c: q = REL[(REL.month == int(c[1])) & (REL.year == 2000 + int(c[2]))]; d = q[-1] if len(q) else None
    if d is None: continue
    g = lambda rx: next((v for v in ([float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", l.split(":", 1)[1])] for l in t.splitlines() if re.match(rx, l, re.I) and ":" in l) if len(v) >= 3 and 50 < v[-1] < 180), [np.nan])[-1]
    on = [v for v in ([float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", l.split(":", 1)[1])] for l in t.splitlines() if re.match(r"\s*On feed \w+ 1\b", l, re.I) and ":" in l) if len(v) >= 3 and 50 < v[-1] < 180][:2]; R[d] = dict(placed=g(r"\s*Placed on Feed"), sold=g(r"\s*Fed Cattle Marketed"), onfeed=on[-1][-1] if on else np.nan)
d = pd.DataFrame(R).T.sort_index(); print(len(d), str(d.index[0])[:10], str(d.index[-1])[:10], d.notna().sum().to_dict(), d.tail(2).to_dict("list"), "gaps over 40 days", [str(x)[:10] for x in d.index[1:][np.diff(d.index).astype("timedelta64[D]").astype(int) > 40]]); d = d - 100
m2, p2 = B.L.load(ext=True); V = ["LIVECOW", "FEEDCOW"]; b = B.L.Book(m2.loc[V], {k: v[V]["1995":] for k, v in p2.items()}); days = b.z.index
def known(s): x = s.dropna().copy(); x.index = x.index + pd.Timedelta(days=1); return x.reindex(days.union(x.index)).ffill(limit=35).reindex(days)
S = {"fewer placed 1m": -d.placed, "fewer placed 3m": -d.placed.rolling(3).mean(), "fewer placed 6m": -d.placed.rolling(6).mean(), "fewer placed 3 to 8 months ago": -d.placed.rolling(6).mean().shift(3), "fewer on feed": -d.onfeed, "on feed falling 3m": -d.onfeed.diff(3), "more sold 3m": d.sold.rolling(3).mean(), "sold less placed 3m": (d.sold - d.placed).rolling(3).mean()}; rows = []
for k, f in S.items():
    z = known(f); z = (z / z.abs().rolling(750, min_periods=200).mean()).clip(-2, 2); y = B.single(b, pd.DataFrame({v: z for v in V})).where(z.shift(2).notna(), axis=0)
    for v in (*V, "both"): x = y.mean(axis=1) if v == "both" else y[v]; B.log("cattle_on_feed", f"{k} {v}", x); rows.append([k, v, B.sr(x), B.sr(x[:"2009"]), B.sr(x["2010":"2017"]), B.sr(x["2018":])])
print(pd.DataFrame(rows, columns="signal market net to09 10-17 18-26".split()).round(2).to_string(index=False)); print("always long", {v: round(B.sr(b.z[v]), 2) for v in V})
