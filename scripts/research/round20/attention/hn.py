"""Hacker News: posts and comments that name a coin or a US company, per day (day D = D-1 20:00 .. D 19:59 UTC, as the page views). One-word names only, no dictionary words -> data/hn.parquet"""
import sys; sys.dont_write_bytecode = True
import time
from pathlib import Path
import pandas as pd
from ch import q, esc
from gkg import norm
ME = Path(__file__).parent; D = ME / "data/hn"; D.mkdir(exist_ok=True)
words = {w.strip().lower() for w in open("/usr/share/dict/words")}
extra = set("nvidia tesla amazon google microsoft netflix".split())
c = pd.read_csv(ME / "data/map_coin.csv", keep_default_na=False); c["nm"] = c.name.map(norm); c["id"] = "coin:" + c.sym
u = pd.read_csv(ME / "data/map_us.csv"); u["nm"] = u.title.map(norm); u["id"] = "us:" + u.j.astype(str)
a = pd.concat([c[["id", "nm"]], u[["id", "nm"]]]); a = a[~a.nm.str.contains(" ") & (a.nm.str.len() >= 5) & (~a.nm.isin(words) | a.nm.isin(extra))].drop_duplicates(); a = a[a.groupby("nm").id.transform("nunique") == 1]
if __name__ == "__main__":
    a.to_csv(ME / "data/hn_names.csv", index=False); print("names", len(a), a.id.str[:2].value_counts().to_dict(), flush=True); v = ",".join(f"'{esc(n)}'" for n in a.nm)
    if sys.argv[1:] == ["tables"]: print(q("select database, name, total_rows from system.tables where name ilike '%hackernews%' or name ilike '%gkg%' or name ilike '%reddit%' or name ilike '%trends%'").to_string()); sys.exit()
    for y in range(2015, 2027):
        for h in (1, 7):
            f = D / f"{y}_{h}.parquet"
            if f.exists(): continue
            t = time.time(); s, e = f"{y}-{h:02}-01", (f"{y}-07-01" if h == 1 else f"{y + 1}-01-01")
            d = q(f"""select w nm, toDate(time + interval 4 hour) d, toUInt32(count()) n, toUInt32(uniqExact(`by`)) who, toUInt32(countIf(type='story')) st from
 (select time, `by`, type, arrayJoin(arrayIntersect(arrayDistinct(splitByNonAlpha(lower(concat(title,' ',text)))), [{v}])) w from {sys.argv[1]} where time>='{s}' and time<'{e}' and deleted=0) group by w, d""")
            d.to_parquet(f); print(y, h, len(d), d.nm.nunique(), round(time.time() - t), "s", flush=True)
