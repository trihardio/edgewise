"""LSE ticks for the Report Day list since 2022: opening (09:29:59 to 09:30:40) and, for evening reports, ten minutes from 15 minutes after acceptance. -> data/ticks/<what>_*.parquet. usage: ticks.py open|eve old|new <row cap>"""
import sys, time, os, numpy as np, pandas as pd; from pathlib import Path
sys.path.insert(0, "src"); from lemma.data import lse
D = Path(__file__).resolve().parent / "data"; O = D / "ticks"; O.mkdir(exist_ok=True); what, tag, CAP = sys.argv[1], sys.argv[2], int(sys.argv[3]); cut = pd.Timestamp("2026-03-01")
if tag == "new": assert (D / "FROZEN.txt").exists()
f = pd.read_parquet(D / ({"fd": "fetch_fd.parquet", "sh": "fetch_sh.parquet"}.get(what, "fetch.parquet"))); f = f[(f.day >= "2022-01-05") & ((f.day < cut) if tag == "old" else (f.day >= cut)) & (f.eve if what == "eve" else True)].sample(frac=1, random_state=23); done = set()   # random order: any stopping point is fair
for p in O.glob(f"{what}_{tag}_*.parquet"): done |= set(pd.read_parquet(p, columns=["row"]).row)
nf = O / f"none_{what}_{tag}.csv"; done |= set(int(x) for x in nf.read_text().split()) if nf.exists() else set()
c = lse.client(); buf = []; n = rows = 0; utc = lambda t: pd.Timestamp(t).tz_localize("America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%S")
def flush():
    global buf
    if buf: p = O / f"{what}_{tag}_{int(time.time())}.parquet"; pd.concat(buf).to_parquet(p.with_suffix(".tmp")); os.replace(p.with_suffix(".tmp"), p); buf = []
print("todo", len(f), "done", len(done), flush=True)
for r in f.itertuples():
    if r.row in done: continue
    if rows > CAP: print("cap"); break
    a, s = (r.day + pd.Timedelta(minutes=569, seconds=59), 41) if what != "eve" else (r.et + pd.Timedelta(minutes=15), 600); q = None
    for k in range(5):
        t = time.time()
        try: q = c.rows("us_stocks", r.ls, "tick", utc(a), utc(a + pd.Timedelta(seconds=s))); break
        except Exception as e:
            m = str(e)
            if "404" in m or "No stored" in m: q = []; break
            print(r.ls, m[:140], flush=True)
            if "rows a day" in m: flush(); sys.exit("rows used up")
            time.sleep(5)
    if q is None: continue
    if q: b = pd.DataFrame(q); b["row"] = r.row; b["s"] = (pd.to_datetime(b.time).dt.tz_localize("UTC") - pd.Timestamp(a).tz_localize("America/New_York")).dt.total_seconds(); buf.append(b.drop(columns="time")); rows += len(b)
    else:
        with open(nf, "a") as h: h.write(f"{r.row}\n")
    n += 1
    if n % 50 == 0: flush(); print(n, rows, flush=True)
    time.sleep(max(0, 1.05 - (time.time() - t)))
flush(); print("finished", n, rows)
