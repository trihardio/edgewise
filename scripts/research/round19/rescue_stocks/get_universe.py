"""Point-in-time S&P 500 / 400 / 600 members: the Wikipedia list as it stood on each quarter's first day (old page revisions, wikitext).
-> data/snaps.json {index: {date: [tickers]}}"""
import json, pandas as pd
from get_universe_api import D, get, ticks
out = {}
for n in ("500", "400", "600"):
    revs, c = [], {}
    while True:
        r = get(action="query", prop="revisions", titles=f"List of S&P {n} companies", rvlimit=500, rvprop="ids|timestamp", **c)
        revs += [(v["timestamp"], v["revid"]) for v in r["query"]["pages"][0].get("revisions", [])]
        if "continue" not in r: break
        c = r["continue"]
    revs.sort(); want = {}
    for d in pd.date_range("2008-01-01", "2026-10-01", freq="QS"):
        p = [v for t, v in revs if t < str(d.date())]
        if p: want[str(d.date())] = p[-1]
    ids = sorted(set(want.values())); txt = {}
    todo = list(ids)
    while todo:
        n0 = len(todo)
        for v in get(action="query", prop="revisions", revids="|".join(map(str, todo[:8])), rvprop="ids|content", rvslots="main")["query"]["pages"][0].get("revisions", []):
            c = v.get("slots", {}).get("main", {}).get("content")
            if c: txt[v["revid"]] = ticks(c); todo.remove(v["revid"])
        if len(todo) == n0: print("no text for", todo[:8]); todo = todo[8:]
    got = {k: txt.get(v, []) for k, v in want.items()}
    print(n, len(revs), {k[:7]: len(v) for k, v in got.items() if k[5:7] in ("01", "07")}, flush=True)
    out["sp" + n] = {k: v for k, v in got.items() if int(n) * .9 < len(v) < int(n) * 1.1}
    (D / "snaps.json").write_text(json.dumps(out)); print("kept", len(out["sp" + n]), min(out["sp" + n], default=None), "ever", len(set().union(*out["sp" + n].values())), flush=True)
