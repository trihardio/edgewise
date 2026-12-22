"""One-time list of the IPOs of the 200 days to 2026-12-21, from the SEC's quarterly lists, into config/round19/lockup_fade.json.

The live book carries it on from the SEC's daily lists. Run: PYTHONPATH=src .venv/bin/python scripts/research/round19/wiring_us/backfill_ipos.py
"""
import json

import pandas as pd

from edgewise.forwardtest import lockup_fade as lf
from edgewise.forwardtest import us_filings as uf

END = pd.Timestamp("2026-12-21")
since = str((END - pd.Timedelta(days=200)).date())
rows = [r for q in ("2026-06-30", "2026-09-30", "2026-12-21") for r in uf.quarter_index(pd.Timestamp(q).date(), {"424B4"})]
rows = sorted({(r[2], r[1]) for r in rows if since <= r[2] <= str(END.date())})
print(len(rows), "424B4 filings of", len({c for _, c in rows}), "companies, last", rows[-1][0])
ipos: dict = {}
for filed, cik in rows:
    if cik not in {c for f, c in rows if f < filed}:  # only a company's first one in the window can be its first ever
        lf.add(ipos, cik, filed)
cfg = json.loads(lf.CONFIG.read_text(encoding="utf-8")) | {"ipos": {"through": rows[-1][0], "list": ipos}}
lf.CONFIG.write_text(json.dumps(cfg, indent=1), encoding="utf-8")
print(len(ipos), "first prospectuses kept")
