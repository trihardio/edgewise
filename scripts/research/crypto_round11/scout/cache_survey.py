"""Scout: survey data/cache/binance_vision (read-only). Writes data/results/research/crypto_round11/scout/cache_survey.json.

For each bar folder: symbols, first/last timestamp overall, symbols by first year, symbols still alive at the end,
cheap gap measure = rows missing against a regular grid between first and last row (zero-volume rows count as present).
Run: .venv/bin/python -I scripts/research/crypto_round11/scout/cache_survey.py
"""
import json
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
B = ROOT / "data" / "cache" / "binance_vision"
OUT = ROOT / "data" / "results" / "research" / "crypto_round11" / "scout"
STEP = {"perp_1h": "1h", "perp_15m": "15min", "premium_1h": "1h", "spot_1d": "1D", "spot_1h": "1h", "spot_4h": "4h"}


def idx(f):
    d = pd.read_parquet(f, columns=[])
    return d.index


res = {}
for folder in ["perp_1h", "perp_15m", "premium_1h", "spot_1d", "spot_1h", "spot_4h", "funding", "funding_archive"]:
    files = sorted((B / folder).glob("*.parquet"))
    firsts, lasts, miss, tot, rows = [], [], 0, 0, 0
    bigmiss = []
    for f in files:
        ix = idx(f)
        if len(ix) == 0:
            continue
        a, z = ix.min(), ix.max()
        firsts.append((f.stem, a))
        lasts.append((f.stem, z))
        rows += len(ix)
        if folder in STEP:
            exp = int((z - a) / pd.Timedelta(STEP[folder])) + 1
            m = exp - len(ix)
            miss += m
            tot += exp
            if m > 24 * (1 if "1d" not in folder else 0.04) and m / exp > 0.01:
                bigmiss.append((f.stem, m, exp))
    r = {
        "n_files": len(files),
        "n_nonempty": len(firsts),
        "first_min": str(min(a for _, a in firsts)),
        "last_max": str(max(z for _, z in lasts)),
        "first_year_counts": dict(sorted(Counter(a.year for _, a in firsts).items())),
        "last_year_counts": dict(sorted(Counter(z.year for _, z in lasts).items())),
        "alive_at_last_max": sum(1 for _, z in lasts if z >= max(z2 for _, z2 in lasts) - pd.Timedelta("3D")),
        "rows": rows,
    }
    if folder in STEP:
        r["grid_missing_rows"] = miss
        r["grid_expected_rows"] = tot
        r["grid_missing_pct"] = round(100 * miss / max(tot, 1), 3)
        r["syms_with_gt1pct_missing"] = len(bigmiss)
        r["worst5"] = sorted(bigmiss, key=lambda x: -x[1])[:5]
    d0 = pd.read_parquet(files[0])
    r["columns"] = list(d0.columns)
    r["index_name"] = d0.index.name
    r["index_dtype"] = str(d0.index.dtype)
    res[folder] = r
    print(folder, r["n_nonempty"], r["first_min"][:10], r["last_max"][:19], r.get("grid_missing_pct"), flush=True)

(OUT / "cache_survey.json").write_text(json.dumps(res, indent=1, default=str))
