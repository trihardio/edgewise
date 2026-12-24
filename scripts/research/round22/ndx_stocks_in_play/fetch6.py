"""Download of data/picks6.parquet: columns d, ls, a, b (New York minutes), dir. One call each. Restart continues."""
import sys, time, os
import pandas as pd
from pathlib import Path
sys.path.insert(0, "src")
from lemma.data import lse
D = Path(__file__).resolve().parent / "data"; CAP = int(float(sys.argv[1])); p = pd.read_parquet(D / "picks6.parquet"); done = set(); buf = {"min": [], "min5": []}; n = rows = 0
for w in buf:
    (D / w).mkdir(exist_ok=True)
    for f in (D / w).glob("part_*.parquet"): done |= {(w, *t) for t in pd.read_parquet(f, columns=["d", "ls"]).drop_duplicates().values.tolist()}
    if (D / w / "none.csv").exists(): done |= {(w, pd.Timestamp(a), b) for a, b in pd.read_csv(D / w / "none.csv", header=None).values}
c = lse.client(); t0 = time.time(); used = c.usage()["rows"]["used_today"]; print("start used", used, "done", len(done), flush=True)
def flush():
    for w, v in buf.items():
        if v: f = D / w / f"part_{int(time.time())}.parquet"; pd.concat(v).to_parquet(f.with_suffix(".tmp")); os.replace(f.with_suffix(".tmp"), f); buf[w] = []
def utc(d, m): return (pd.Timestamp(d) + pd.Timedelta(minutes=int(m))).tz_localize("America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%S")
for d, s, a, b, w in p[["d", "ls", "a", "b", "dir"]].itertuples(index=False):
    if (w, d, s) in done: continue
    if used + rows > CAP: print("cap reached"); break
    r = None
    for k in range(6):
        t = time.time()
        try: r = c.rows("us_stocks", s, "1m", utc(d, a), utc(d, b)); break
        except Exception as e:
            m = str(e)
            if "exhausted" in m and "rows" in m: flush(); print("rows exhausted", flush=True); sys.exit()
            if "404" in m or "No stored" in m: r = []; break
            time.sleep(5 if "local-limit" in m or "calls" in m else 10)
            if k == 5: print("ERR", d, s, m[:120], flush=True)
    if r is None: continue
    if r: q = pd.DataFrame(r); q["d"], q["ls"], q["time"] = d, s, pd.to_datetime(q.time); q[["open", "high", "low", "close", "volume"]] = q[["open", "high", "low", "close", "volume"]].astype("float32"); buf[w].append(q); rows += len(q)
    else: open(D / w / "none.csv", "a").write(f"{d.date()},{s}\n")
    n += 1
    if n % 200 == 0: flush(); print(n, rows, round(time.time() - t0), flush=True)
    time.sleep(max(0, 1.03 - (time.time() - t)))
flush(); print("end", n, rows, c.usage()["rows"], flush=True)
