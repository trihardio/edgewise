"""Binance daily metrics files 2026-10-31 to 2026-12-22 for the members of November (list on disk) and December (100 most traded of November). Last value of each day."""
import io, json, sys, time, urllib.error, urllib.parse, urllib.request, zipfile
from pathlib import Path

import pandas as pd

from ev import D, H, panel

mem = json.loads((H.parents[3] / "data/cache/binance_vision/perp_members_100.json").read_text())
o, f, q = panel()
import re
full = {re.sub(r"^1(?:000)+", "", c[:-4]): c for c in pd.read_parquet(D / "dec_open.parquet").columns}
dec = [full[c] for c in q[(q.index >= "2026-11-01") & (q.index < "2026-12-01")].sum().nlargest(110).index if c in full][:100]
json.dump(dec, open(D / "members_dec.json", "w"))
jobs = [(s, d) for d in pd.date_range("2026-10-31", "2026-12-22") for s in (mem["2026-11"] if d < pd.Timestamp("2026-11-30") else dec)]
P = D / "met.jsonl"
done = {(x["sym"], x["day"]) for x in map(json.loads, P.open())} if P.exists() else set()
print(len(jobs), "files, on disk", len(done), flush=True)
with P.open("a") as fh:
    for k, (s, d) in enumerate(jobs):
        day = str(d.date())
        if (s, day) in done:
            continue
        e = urllib.parse.quote(s)
        row = dict(sym=s, day=day)
        for t in range(5):
            try:
                raw = urllib.request.urlopen(urllib.request.Request(f"https://data.binance.vision/data/futures/um/daily/metrics/{e}/{e}-metrics-{day}.zip", headers={"User-Agent": "paper-research-reader"}), timeout=30).read()
                z = zipfile.ZipFile(io.BytesIO(raw))
                m = pd.read_csv(z.open(z.namelist()[0])).sort_values("create_time")
                for a, c in (("ttp", "sum_toptrader_long_short_ratio"), ("tta", "count_toptrader_long_short_ratio"), ("ls", "count_long_short_ratio")):
                    v = pd.to_numeric(m[c], errors="coerce")
                    v = v[v > 0]
                    row[a] = float(v.iloc[-1]) if len(v) else None
                break
            except urllib.error.HTTPError as x:
                if x.code == 404:
                    break
                time.sleep(5)
            except OSError:
                time.sleep(5 * (t + 1))
        fh.write(json.dumps(row) + "\n")
        if k % 500 == 0:
            fh.flush()
            print(k, day, s, row.get("ttp"), flush=True)
print("done", flush=True)
