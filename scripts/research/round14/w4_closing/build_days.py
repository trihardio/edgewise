"""Step 1: bar sanity + the stock-day table (work/days.parquet). Run: .venv/bin/python build_days.py [--workers 4]"""
import argparse, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=4); w = ap.parse_args().workers
    codes = core.kb.codes("minutes")
    with ProcessPoolExecutor(w) as ex:
        rows = [r for part in ex.map(core.day_rows, codes, chunksize=8) for r in part]
    df = pd.DataFrame(rows)
    df.to_parquet(core.WORK / "days.parquet")
    print(len(codes), "files,", len(df), "stock-days")
