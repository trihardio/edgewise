"""Is a Binance perp-first coin really new on Binance, or the same coin as an existing Binance spot pair under another
ticker (LUNA2 = LUNA, a rename, a 1000x form)? For each perp-first coin (sub no_spot / spot_later), compare its perp
daily closes over its first 30 days with every Binance spot pair's closes on the same days (cut bars). A twin = the
log price ratio is flat (sd < 1%) at a power of ten (|log10 ratio - round| < 0.01), on at least 10 shared days.

  .venv/bin/python -I scripts/research/round8/listing-coverage/twin_check.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402


def main():
    E = pd.read_parquet(C.OUT / "binance_events.parquet")
    B = pd.read_parquet(C.OUT / "binance_perp_1d.parquet")
    cl = {s: d["close"] for s in C.spot_symbols() if (d := C.spot_daily(s)) is not None}
    S = pd.DataFrame(cl)
    assert S.index.max() < C.CUT
    out = []
    for r in E[E["sub"].isin(["no_spot", "spot_later"])].itertuples():
        pc = B[B.perp == r.perp]["close"]
        pc = pc[pc.index < r.perp_first + pd.Timedelta("30D")]
        sub = S.reindex(pc.index)
        lr = np.log10(sub.div(pc, axis=0))
        n = lr.notna().sum()
        sd = lr.std()
        md = lr.median()
        ok = (n >= 10) & (sd < 0.01 / np.log(10)) & ((md - md.round()).abs() < 0.01)
        tw = list(ok[ok].index)
        out.append({"perp": r.perp, "twins": ",".join(tw)})
        print(r.perp, "twin spot pairs:", tw or "none")
    pd.DataFrame(out).to_csv(C.OUT / "binance_twins.csv", index=False)


if __name__ == "__main__":
    main()
