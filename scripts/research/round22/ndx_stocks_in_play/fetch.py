"""One call a stock-day: 1-minute bars 09:20 to 16:00 New York from LSE -> data/min/part_*.parquet. Stops at the row cap. Restart continues."""
import sys, time, os
import pandas as pd
from pathlib import Path
sys.path.insert(0, "src")
from lemma.data import lse
D = Path(__file__).resolve().parent / "data"; (D / "min").mkdir(exist_ok=True); CAP = int(float(sys.argv[1])); LIST = sys.argv[2] if len(sys.argv) > 2 else "picks"
p = pd.read_parquet(D / f"{LIST}.parquet"); done = set()
for f in (D / "min").glob("part_*.parquet"): done |= set(map(tuple, pd.read_parquet(f, columns=["d", "ls"]).drop_duplicates().values.tolist()))
if (D / "min/none.csv").exists(): done |= {(pd.Timestamp(a), b) for a, b in pd.read_csv(D / "min/none.csv", header=None).values}
c = lse.client(); buf = []; t0 = time.time(); used = c.usage()["rows"]["used_today"]; print("start used", used, "done", len(done), flush=True); n = rows = 0
def flush():
    global buf
    if buf: f = D / "min" / f"part_{int(time.time())}.parquet"; pd.concat(buf).to_parquet(f.with_suffix(".tmp")); os.replace(f.with_suffix(".tmp"), f); buf = []
def utc(d, h, m): return (pd.Timestamp(d) + pd.Timedelta(hours=h, minutes=m)).tz_localize("America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%S")
if "full" not in p: p["full"] = True
for d, s, full in p[["d", "ls", "full"]].itertuples(index=False):
    if (d, s) in done: continue
    if used + rows > CAP: print("cap reached"); break
    for k in range(6):
        t = time.time()
        try:
            r = c.rows("us_stocks", s, "1m", utc(d, 9, 20), utc(d, 16, 0) if full else utc(d, 10, 31)); break
        except Exception as e:
            r = None; m = str(e)
            if "exhausted" in m and "rows" in m: flush(); print("rows exhausted", flush=True); sys.exit()
            if "404" in m or "No stored" in m: r = []; break
            time.sleep(5 if "local-limit" in m or "calls" in m else 10)
            if k == 5: print("ERR", d, s, m[:120], flush=True)
    if r is None: continue
    if r:
        q = pd.DataFrame(r); q["d"] = d; q["ls"] = s; q["time"] = pd.to_datetime(q.time); q[["open", "high", "low", "close", "volume"]] = q[["open", "high", "low", "close", "volume"]].astype("float32"); buf.append(q); rows += len(q)
    else: open(D / "min/none.csv", "a").write(f"{d.date()},{s}\n")
    n += 1
    if n % 200 == 0: flush(); print(n, rows, round(time.time() - t0), flush=True)
    time.sleep(max(0, 1.08 - (time.time() - t)))
flush(); print("end", n, rows, c.usage()["rows"], flush=True)
