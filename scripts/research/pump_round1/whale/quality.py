"""Data-quality counts for the report (no returns): metrics files requested / fetched / missing by year, rows per day,
NaN or zero readings by year, and event coverage (all three 24 h readings present at the event bar) by kind and set."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

COLS = {"W": "sum_toptrader_long_short_ratio", "A": "count_long_short_ratio", "OI": "sum_open_interest"}


def main() -> None:
    need = json.loads((lib.OUT / "needed_days.json").read_text())
    req = pd.Series([d[:4] for v in need.values() for d in v]).value_counts().sort_index()
    miss = pd.Series([json.loads(x)["day"][:4] for x in open(lib.OUT / "fetch_missing.jsonl")]).value_counts()
    rows, bad, files = {}, {}, 0
    short_days = 0
    for s in need:
        m = lib.metrics(s)
        if m is None:
            continue
        y = m.index.year
        per_day = m.groupby(m.index.normalize()).size()
        files += len(per_day)
        short_days += int((per_day < 280).sum())
        for k, c in COLS.items():
            b = (m[c].isna() | (m[c] <= 0)).groupby(y).sum()
            for yy, n in b.items():
                bad[(k, yy)] = bad.get((k, yy), 0) + int(n)
        for yy, n in pd.Series(1, index=m.index).groupby(y).sum().items():
            rows[yy] = rows.get(yy, 0) + int(n)
    out = {"requested_by_year": req.to_dict(), "missing_by_year": miss.to_dict(), "days_with_rows": files,
           "days_under_280_rows": short_days, "rows_by_year": rows,
           "bad_by_year": {f"{k}-{y}": n for (k, y), n in sorted(bad.items())}}
    E = pd.read_parquet(lib.OUT / "events.parquet").reset_index(names="eid")
    F = pd.read_parquet(lib.OUT / "flows.parquet")
    j = F[F.w == 0].merge(E[["eid", "kind", "set"]], on="eid")
    j["ok"] = j["dW24"].notna() & j["dA24"].notna() & j["dOI24"].notna()
    j["fund_ok"] = j["fund"].notna()
    cov = j.groupby(["kind", "set"]).agg(n=("ok", "size"), readings=("ok", "sum"), funding=("fund_ok", "sum"))
    out["coverage"] = {f"{k}/{s}": r for (k, s), r in cov.to_dict("index").items()}
    (lib.OUT / "quality.json").write_text(json.dumps(out, indent=1, default=int))
    print(json.dumps(out, default=int)[:3500])


if __name__ == "__main__":
    main()
