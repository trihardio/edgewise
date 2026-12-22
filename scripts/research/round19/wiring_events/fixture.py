"""The fixture of tests/test_idx_events.py: twelve stocks on the Yahoo panel, their titles, cum-dates and split days, and what the
lab's own book did with those stocks alone in 2026. Usage: fixture.py CAL"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT, LAB = HERE.parents[3], HERE.parent / "events"
CAL = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(LAB), str(ROOT / "src")]
os.chdir(LAB)
import idx_book as lab

from edgewise.forwardtest import idx_events as e
from edgewise.forwardtest import idx_panel

ev = lab.events(P=(.05, False, 90, .25), H=(.08, 60, False))
_, t, _ = lab.book(ev, 20, start="2026-01-02")
pick = [c for k, n in (("P", 6), ("S", 3), ("H", 4)) for c in t[(t.k == k) & ~t.code.isin(["VKTR", "DSSA"])]  # VKTR: Yahoo re-adjusted it since; DSSA: its split makes a lot affordable afterwards
       .code.drop_duplicates().tail(n)]
pick = sorted(set(pick))
_, want, _ = lab.book(ev[ev.j.isin([lab.cols[c] for c in pick])], 20, start="2026-01-02")
panel = idx_panel.load(pd.Timestamp("2026-12-21"))
syms = [f"{c}.JK" for c in pick]
D = panel["close"].index[-560:]
x = pd.concat([pd.read_parquet(p) for p in sorted((LAB / "data/idx_ann").glob("*.parquet"))]).drop_duplicates("Id2")
x["code"] = x.code.str.strip().str[:4]
x = x[x.code.isin(pick)]
titles = {i: {"t": a, "code": c, "k": k, "title": j, "files": [], "got": 0.0} for i, a, c, j in
          zip(x.Id2, x.TglPengumuman, x.code, x.JudulPengumuman, strict=True) if (k := e.kind(" ".join(j.lower().split())))}
cum = {}
for c, d, words in json.loads(CAL.read_text()):
    if c.strip() in pick and "tanggal cum" in words.lower() and "dividen" in words.lower():
        cum.setdefault(c.strip(), []).append(d)
split = {}
for q in lab.SP.itertuples():
    if q.end < 10**5 and lab.names[q.j] in pick:
        split.setdefault(lab.names[q.j], []).append(lab.D[q.end].date().isoformat())
trades = [[r.code, r.k, str(r._3.date()), str(r.out.date()), round(r.ret, 5)] for r in want.itertuples()]
out = ROOT / "tests/fixtures/round19/idx_events.npz"
np.savez_compressed(out, days=D.values.astype("datetime64[D]"), syms=np.array(syms),
                    **{k: panel[k].reindex(columns=syms).loc[D].to_numpy(np.float64) for k in idx_panel.FIELDS},
                    meta=json.dumps({"titles": titles, "cum": cum, "split": split, "trades": trades}))
print(pick, len(titles), "titles", out.stat().st_size // 1000, "KB")
for r in trades:
    print(r)
