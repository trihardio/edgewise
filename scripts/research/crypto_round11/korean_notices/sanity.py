"""Step 2: bar sanity (protocol): flat bars (open = high = low = close) and zero or missing opens by year, on the
event coins' traded 1h bars in the window being read, and on the 1-minute downloads. No return is computed.
Usage: sanity.py [holdout]"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import knlib as L  # noqa: E402
import run_design as D  # noqa: E402


def count(df: pd.DataFrame) -> pd.DataFrame:
    flat = (df.open == df.high) & (df.high == df.low) & (df.low == df.close)
    zero = (df.open <= 0) | df.open.isna()
    return pd.DataFrame(dict(bars=1, flat=flat.astype(int), zero_open=zero.astype(int)), index=df.index).groupby(df.index.year).sum()


def main():
    holdout = len(sys.argv) > 1 and sys.argv[1] == "holdout"
    ev = D.load_events(holdout)
    parts = []
    for s in sorted(set(ev.perp)):
        b = L.load_bars(s, holdout)
        if holdout:
            b = b[b.index >= L.CUT - pd.Timedelta(days=31)]
        parts.append(count(b))
    h1 = pd.concat(parts).groupby(level=0).sum() if parts else pd.DataFrame()
    m = sorted((L.DL / "perp_1m").glob("*.parquet")) if (L.DL / "perp_1m").exists() else []
    m1 = count(pd.concat([pd.read_parquet(f) for f in m])) if m else pd.DataFrame()
    tag = "holdout" if holdout else "design"
    out = {"1h_event_coins": {int(k): v for k, v in h1.to_dict("index").items()},
           "1m_downloads": {int(k): v for k, v in m1.to_dict("index").items()}, "coins": len(parts), "files_1m": len(m)}
    (L.OUT / f"sanity_{tag}.json").write_text(json.dumps(out, indent=1, default=int))
    print(tag, json.dumps(out, default=int)[:1500])


if __name__ == "__main__":
    main()
