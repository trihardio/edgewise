"""Quoted spread around the open, at noon and at the close on a random sample of picked stock-days (LSE ticks carry bid and ask, last five years). -> data/ticks.parquet"""
import sys, time
import pandas as pd
from pathlib import Path
sys.path.insert(0, "src")
from lemma.data import lse
D = Path(__file__).resolve().parent / "data"; CAP = int(float(sys.argv[1])); n = int(sys.argv[2])
W = (((9, 30, 0), 20, "open20s"), ((9, 31, 0), 15, "0931"), ((9, 35, 0), 15, "0935"), ((10, 0, 0), 15, "1000"), ((12, 0, 0), 30, "1200"), ((15, 59, 0), 15, "1559"))
p = pd.read_parquet(D / "picks.parquet"); p = p[(p.d >= pd.Timestamp(2022, 1, 5)) & p.tag.str.contains("S|P")].sample(n, random_state=5); c = lse.client(); buf = []; used = 0


def go(f):
    for _ in range(5):
        try:
            return f()
        except Exception as e:
            m = str(e)
            if "404" in m or "No stored" in m: return None
            print(m[:150], flush=True); time.sleep(6)


for d, s, tag in p[["d", "ls", "tag"]].itertuples(index=False):
    for (h, m, sec), dur, w in W:
        a = (pd.Timestamp(d) + pd.Timedelta(hours=h, minutes=m, seconds=sec)).tz_localize("America/New_York").tz_convert("UTC")
        r = go(lambda: c.rows("us_stocks", s, "tick", a.strftime("%Y-%m-%dT%H:%M:%S"), (a + pd.Timedelta(seconds=dur)).strftime("%Y-%m-%dT%H:%M:%S")))
        if r: q = pd.DataFrame(r); q["d"], q["ls"], q["w"], q["tag"] = d, s, w, tag; buf.append(q); used += len(q)
        if r and len(buf) < 4: print(q.head(2).to_string(), len(q), flush=True)
        time.sleep(1.05)
    if used > CAP: break
o = pd.concat(buf); o.to_parquet(D / "ticks.parquet"); print("rows", used, c.usage()["rows"]["used_today"], o.columns.tolist())
