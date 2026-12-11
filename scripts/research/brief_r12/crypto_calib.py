"""Round 12, part C for crypto: reliability of the stored models' chances on their 2024-26 test outputs (look 2, spent:
used only to say whether the shown number is off, PREREG.md). Run: .venv/bin/python scripts/research/brief_r12/crypto_calib.py"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ihsg import OUT, ROOT, reliability

RES = ROOT / "data" / "results" / "research"
out = {}
for name, path in [(f"hourly_{s}_{h}", RES / "crypto_hourly" / f"test_{s}_{h}.parquet") for s in ("btc", "alts") for h in (1, 2, 3, 4)] + \
        [(f"daily_{s}", RES / "crypto_daily" / f"test_{s}.parquet") for s in ("btc", "alts")]:
    d = pd.read_parquet(path)
    d = d[d["y"] != 0]
    out[name] = r = reliability(d["p"].to_numpy(), (d["y"] > 0).to_numpy(float))
    print(f"{name:<14} n={r['n']:<6} ECE {r['ece'] * 100:.2f}pt  worst bin (100+ rows) {r['worst'] * 100:.2f}pt  a={r['a']:.2f}  off={r['off']}")
(OUT / "crypto_calib.json").write_text(json.dumps(out, indent=1))
