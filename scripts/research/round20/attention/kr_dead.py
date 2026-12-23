"""Korea: delisted companies with a Korean Wikipedia article (Wikidata's list is mostly live names). Title = the KRX name; kept when the article's first lines say it is a company. Writes data/map_kr2.csv (live + dead)
and data/map_kr_dead.csv (dead only, for the redirect and page view downloads)."""
import sys; sys.dont_write_bytecode = True
import json, re, urllib.parse
from pathlib import Path
import numpy as np, pandas as pd
import net
ME = Path(__file__).parent; m = pd.read_csv(ME / "data/map_kr.csv", dtype=str); nm = pd.read_parquet(ME / "data/marcap/2015.parquet", columns=["Code", "Name"]).drop_duplicates("Code", keep="last").rename(columns={"Code": "code", "Name": "name"})
k = pd.read_parquet(ME.parent / "asia_stocks/data/kr_list.parquet"); nm = pd.concat([nm, k[["code", "name"]]]).drop_duplicates("code"); S = {}
for f in sorted((ME / "data/marcap").glob("20??.parquet")):
    x = pd.read_parquet(f); x["val"] = x.Amount if "Amount" in x else x.Volume * x.Close.astype("f8"); g = x.groupby("Code").agg(v=("val", lambda v: np.percentile(v, 90)), a=("Date", "min"), b=("Date", "max"))
    for c, v, a, b in g.itertuples(): o = S.get(c, (0, a, b)); S[c] = (max(o[0], v), o[1], b)
s = pd.DataFrame([(c, *v) for c, v in S.items()], columns=["code", "top", "first", "last"]); d = s[(s["last"] < "2026-12-01") & (s.top > 2e9) & ~s.code.isin(m.id) & s.code.str.endswith("0")].merge(nm, on="code", how="left"); print("codes", len(s), "dead and once liquid", len(d), "without a name", int(d.name.isna().sum())); d = d.dropna(subset=["name"]); d = d[~d.name.str.contains("스팩|기업인수")]; rows = []; T = list(dict.fromkeys(d.name)); print(len(T), "names", flush=True)
for i in range(0, len(T), 20):
    q = json.loads(net.get("https://ko.wikipedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", prop="extracts", exintro=1, explaintext=1, exchars=300, exlimit=20, titles="|".join(T[i:i + 20]), redirects=1, format="json", formatversion=2)), pause=2))["query"]; back = {x["to"]: x["from"] for z in ("normalized", "redirects") for x in q.get(z, [])}
    for g in q["pages"]:
        t = o = g["title"]
        for _ in range(3): o = back.get(o, o)
        if not g.get("missing"): rows.append((o, t, g.get("extract", "")[:300].replace("\n", " ")))
r = pd.DataFrame(rows, columns=["name", "title", "x"]).merge(d[["code", "name", "last"]], on="name"); co = r.x.str.contains("기업|회사|업체|상장|제조|은행|증권|주식"); r.to_csv(ME / "data/kr_dead.csv", index=False); print(len(r), "articles", int(co.sum()), "companies"); print("; ".join(f"{a}>{b}" for a, b in zip(r[co].name, r[co].title))[:1500]); print("NOT", "; ".join(r[~co].name)[:500])
k = r[co & ~r.title.isin(m.title)].drop_duplicates("title"); pd.concat([m, pd.DataFrame(dict(id=k.code, title=k.title, name=k.name, dead=k["last"].dt.date.astype(str)))]).to_csv(ME / "data/map_kr2.csv", index=False); k[["code", "title"]].rename(columns={"code": "id"}).to_csv(ME / "data/map_kr_dead.csv", index=False); print("added", len(k), "same article as a live firm", int(r[co].title.isin(m.title).sum()))
