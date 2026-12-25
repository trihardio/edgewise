"""LSE minute bars from five minutes before acceptance (earliest 15:50 of the evening) to 16:05 of the buying day -> data/min/<tag>_*.parquet. usage: fetch.py old|new <row cap>. old = before March 2026 (design), new = after (only once the rule is frozen)."""
import sys, time, os, pandas as pd; from pathlib import Path
sys.path.insert(0, "src"); from lemma.data import lse
D = Path(__file__).resolve().parent / "data"; (D / "min").mkdir(exist_ok=True); tag, CAP = sys.argv[1], int(sys.argv[2]); cut = pd.Timestamp("2026-03-01")
if tag == "new": assert (D / "FROZEN.txt").exists()
SESS = len(sys.argv) > 3; f = pd.read_parquet(D / ("fetch_sess.parquet" if SESS else "fetch.parquet")); f = f[(f.day < cut) if tag == "old" else (f.day >= cut)].sort_values("day", ascending=False); done = set(); base = tag; tag = tag + ("s" if SESS else "")
for p in (D / "min").glob(f"{tag}_*.parquet"): done |= set(pd.read_parquet(p, columns=["row"]).row)
nf = D / "min" / f"none_{tag}.csv"; done |= set(int(x) for x in nf.read_text().split()) if nf.exists() else set()
c = lse.client(); buf = []; n = rows = 0; utc = lambda t: pd.Timestamp(t).tz_localize("America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%S")
def flush():
    global buf
    if buf: p = D / "min" / f"{tag}_{int(time.time())}.parquet"; pd.concat(buf).to_parquet(p.with_suffix(".tmp")); os.replace(p.with_suffix(".tmp"), p); buf = []
print("todo", len(f), "done", len(done), c.usage()["rows"], flush=True)
for r in f.itertuples():
    if r.row in done: continue
    if rows > CAP: print("cap"); break
    a = max(r.et - pd.Timedelta(minutes=5), pd.Timestamp(r.day) - pd.Timedelta(days=4)); a = a if not r.eve else pd.Timestamp(r.et.date()) + pd.Timedelta(hours=15, minutes=50)
    if r.late: a = pd.Timestamp(r.day) + pd.Timedelta(hours=4)
    q = None
    for k in range(5):
        t = time.time()
        try: q = c.rows("us_stocks", r.ls, "1m", utc(a), utc(pd.Timestamp(r.day) + pd.Timedelta(hours=16, minutes=5))); break
        except Exception as e:
            m = str(e)
            if "404" in m or "No stored" in m: q = []; break
            print(r.ls, m[:120], flush=True)
            if "rows a day" in m or "exhausted" in m: flush(); sys.exit("rows exhausted")
            time.sleep(5)
    if q is None: continue
    if q: b = pd.DataFrame(q); b["row"] = r.row; buf.append(b); rows += len(b)
    else:
        with open(nf, "a") as h: h.write(f"{r.row}\n")
    n += 1
    if n == 1 and q: print(b.head(2).to_string(), flush=True)
    if n % 100 == 0: flush(); print(n, rows, r.day.date(), flush=True)
    time.sleep(max(0, 1.05 - (time.time() - t)))
flush(); print("finished", n, rows, c.usage()["rows"]["used_today"])
