"""Ticks of 09:30:00-09:30:06 for the 10+10 candidates of the limit-on-open book (Nasdaq-listed, $50m+) on random days since January 2022. Whole days, random order, so any stopping point is fair. Restart continues. -> data/auction3/part_*.parquet"""
import sys, time, glob, os
import numpy as np, pandas as pd
sys.path.insert(0, "src")
import book4 as B
from lemma.data import lse
D = B.D; O = D / "auction3"; O.mkdir(exist_ok=True); ND = int(sys.argv[1]); a = B.a[B.a.nq & (B.a.d >= pd.Timestamp(2022, 1, 5))]; days = np.random.default_rng(22).permutation(np.sort(a.d.unique()))[:ND]; u = a[a.d.isin(days)]; s, l = B.legs(u, "mix", 10)
p = pd.concat([s.assign(side=-1), l.assign(side=1)])[["d", "sym", "side"]]; p["g"] = p.d.map({d: i for i, d in enumerate(days)}); p["ls"] = p.sym.str.replace("-", ".", regex=False); p = p.sort_values(["g", "side", "ls"]).drop_duplicates(["d", "ls"]); p.to_parquet(D / "picks_auction3.parquet"); del a, u, B; print("names", len(p), "days", p.d.nunique(), flush=True)
done = set(); [done.update(pd.read_parquet(f, columns=["d", "ls"]).drop_duplicates().itertuples(index=False, name=None)) for f in glob.glob(str(O / "part_*.parquet"))]; c = lse.client(); buf = []; n = miss = rows = 0; t1 = time.time()
def flush():
    global buf
    if buf: f = O / f"part_{int(time.time())}.parquet"; pd.concat(buf).to_parquet(f.with_suffix(".tmp")); os.replace(f.with_suffix(".tmp"), f); buf = []
for d, s in p[["d", "ls"]].itertuples(index=False):
    if (d, s) in done: continue
    t0 = (pd.Timestamp(d) + pd.Timedelta(minutes=570)).tz_localize("America/New_York").tz_convert("UTC"); r = None
    for k in range(40):
        try: r = c.rows("us_stocks", s, "tick", t0.strftime("%Y-%m-%dT%H:%M:%S"), (t0 + pd.Timedelta(seconds=6)).strftime("%Y-%m-%dT%H:%M:%S")); break
        except Exception as e:
            m = str(e)
            if "404" in m or "No stored" in m: break
            if "exhausted" in m and "rows" in m: flush(); print("rows exhausted"); sys.exit()
            time.sleep(2)
    n += 1
    if r: z = pd.DataFrame(r)[["time", "price", "size"]]; z["s"] = (pd.to_datetime(z.time).dt.tz_localize("UTC") - t0).dt.total_seconds(); buf.append(z.drop(columns="time").assign(d=d, ls=s)); rows += len(z)
    else: miss += 1
    if n % 100 == 0: flush(); print(n, rows, miss, round(time.time() - t1), flush=True)
    time.sleep(.6)
flush(); print("end", n, rows, miss, c.usage()["rows"], flush=True)
