"""All titles that lead to an article (prop=redirects). redirects.py <in csv with column title> <lang> <out>"""
import sys; sys.dont_write_bytecode = True
import json, urllib.parse, pandas as pd
from net import get
src, lang, out = sys.argv[1:4]; T = list(dict.fromkeys(pd.read_csv(src, dtype=str).title.dropna())); rows = []
for i in range(0, len(T), 50):
    print(i, len(rows), flush=True)
    p = dict(action="query", prop="redirects", titles="|".join(T[i:i + 50]), rdlimit="max", rdnamespace="0", format="json", formatversion="2", redirects="1"); cont = {}
    while True:
        u = f"https://{lang}.wikipedia.org/w/api.php?" + urllib.parse.urlencode({**p, **cont})
        d = json.loads(get(u, pause=2))
        q = d["query"]
        back = {x["to"]: x["from"] for k in ("normalized", "redirects") for x in q.get(k, [])}
        for g in q["pages"]:
            t = g["title"]; o = t
            for _ in range(3): o = back.get(o, o)
            for x in [t, o] + [r["title"] for r in g.get("redirects", [])]: rows.append((o, x))
        cont = d.get("continue", {})
        if not cont: break
r = pd.DataFrame(rows, columns=["title", "path"]).drop_duplicates(); r["path"] = r.path.str.replace(" ", "_"); r.to_csv(out, index=False); print(len(T), "articles", len(r), "titles")
