"""Hourly Wikipedia views -> one row per id and attention day D = labels D-1 20:00 .. D 19:00 UTC (the 19:00 file is out by about 22:00-23:40 UTC, so the
number is known before the next open of every market here). fetch_wiki.py <redirect csv: title,path> <map csv: id column, title> <id col> <lang> <out> [chunk]"""
import sys; sys.dont_write_bytecode = True
import time
from pathlib import Path
import pandas as pd
from ch import q, esc
red, mp, idc, lang, out = sys.argv[1:6]; n = int(sys.argv[6]) if len(sys.argv) > 6 else 150; TB = sys.argv[7] if len(sys.argv) > 7 else "wikistat"  # wikistat_pagecounts_old = 2007-12..2013-08, bots included
r = pd.read_csv(red, dtype=str, keep_default_na=False).merge(pd.read_csv(mp, dtype={idc: str})[[idc, "title"]].dropna(), on="title"); r["g"] = pd.factorize(r[idc])[0]
r = r.drop_duplicates(["g", "path"]); r = r[r.groupby("path").g.transform("nunique") == 1]; key = r.drop_duplicates("g").set_index("g")[idc]
D = Path(out).with_suffix(""); D.mkdir(exist_ok=True)
for c in range(0, len(key), n):
    f = D / f"{c}.parquet"
    if f.exists(): continue
    x = r[(r.g >= c) & (r.g < c + n)]; t0 = time.time()
    v = ",".join(f"({g},'{esc(p)}')" for g, p in zip(x.g, x.path)); L = ",".join(f"'{esc(p)}'" for p in x.path)
    d = q(f"""with m as (select * from values('g UInt32, path String', {v}))
 select m.g g, toDate(w.time + interval 4 hour) d, toUInt32(sum(w.hits)) h, toUInt32(sumIf(w.hits, w.subproject!='')) mob from datasets.{TB} w join m on m.path=w.path
 where w.path in ({L}) and w.project='{lang}' and w.time>='{"2007-12-01 00:00:00" if "old" in TB else "2015-05-01 20:00:00"}' group by g, d order by g, d""")
    mb = d.attrs.get("mb", 0); d["id"] = d.g.map(key); d.drop(columns="g").to_parquet(f); print(c, len(x), len(d), round(mb, 1), "MB", round(time.time() - t0, 1), "s", flush=True)
a = pd.concat([pd.read_parquet(p) for p in D.glob("*.parquet")]); a["d"] = pd.to_datetime(a.d); a.to_parquet(out); print("done", len(a), a.id.nunique(), a.d.min(), a.d.max())
