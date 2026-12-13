"""PIT top 250 / top 40 for 2026-12 with crypto_pit_data.pit_members unchanged (paths and loader patched to this folder).
Check: every earlier month must equal the shared stored list."""
import json
import tempfile
from pathlib import Path

import pandas as pd

import bc
import crypto_pit_data as P

new = json.loads((bc.OUT / "new_spot_pairs.json").read_text())
syms = json.loads((bc.BV / "spot_symbols.json").read_text())  # the shared symbol set (new pairs: a fault, reported)
missing = [s for s in new if P.is_coin(s)]
P.load = lambda s, tf="1d": bc.load(s, tf)
P.symbols = lambda refresh=False: syms
P.OPEN_MONTH = pd.Timestamp("2026-12-01", tz="UTC")
P.CACHE = Path(tempfile.mkdtemp())
res = {}
for n in (250, 100, 40):
    m = P.pit_members(n, refresh=True)
    old = json.loads((bc.BV / f"pit_top{n}.json").read_text())
    same = sum(m[k] == old[k] for k in old)
    diff = [k for k in old if m[k] != old[k]]
    (bc.OUT / f"pit_top{n}_2026-12.json").write_text(json.dumps(m["2026-12"]))
    res[n] = {"months_equal": same, "months": len(old), "differ": diff[:5], "dec_n": len(m["2026-12"]),
              "dec_new_vs_nov": len(set(m["2026-12"]) - set(old["2026-11"]))}
res["coins_missing_from_shared_symbols"] = missing
print({k: v for k, v in res.items() if k != "coins_missing_from_shared_symbols"}, len(missing))
(bc.OUT / "pit_dec_check.json").write_text(json.dumps(res, indent=1))
