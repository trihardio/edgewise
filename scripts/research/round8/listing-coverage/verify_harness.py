"""Check this study's panel and signal code (study.frame / rule_sig / run) against the round-7 REAL-ENGINE trades of the
frozen rule: same inputs as the engine run (spot bars from the perp's first candle, age = days since the first spot bar of
the current listing segment, flat funding), design entries before 2024-07-01. Trades are matched by (coin, entry day).

  .venv/bin/python -I scripts/research/round8/listing-coverage/verify_harness.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import study as S  # noqa: E402


def main():
    L = pd.read_parquet(C.ROOT / "data/results/research/crypto_round7/listing/listings.parquet")
    L = L[L.perp.notna() & L.perp_first.notna()]
    frames, meta = [], []
    for r in L.itertuples():
        d = C.spot_daily(r.sym)
        if d is None:
            continue
        segs = (pd.Series(d.index).diff() > pd.Timedelta("2D")).cumsum().to_numpy()
        start = pd.Series(d.index).groupby(segs).transform("first").to_numpy()
        d = d.assign(seg_start=start)
        d = d[d.index >= r.perp_first.floor("D")]          # what the live scan loads on .P candles
        if d.empty:
            continue
        f = S.frame(r.sym, d, None)
        f["seg_start"] = d["seg_start"].to_numpy()
        frames.append(f)
        meta.append({"key": r.sym, "coin": r.sym})
    P = S.Panel(frames)
    age = (pd.to_datetime(P.df["time"]) - pd.to_datetime(P.df["seg_start"], utc=True)).dt.days.to_numpy(float)
    sig, dist = S.rule_sig(P, age)
    a = S.run(P, sig, dist)
    mine = pd.DataFrame({"symbol": P.key[a["i"]], "day": P.day[a["i"]], "r": a["r"]})
    d = next((C.OUT / "r7_engine_repro" / "trades").glob("listing-short-1-*"))
    t = pd.concat([x for f in sorted(d.glob("*.parquet")) if not (x := pd.read_parquet(f)).empty and "entry_time" in x])
    t = t[~t.x2]
    t["day"] = (t.entry_time.dt.floor("D") - C.EPOCH).dt.days
    m = mine.merge(t[["symbol", "day", "r"]], on=["symbol", "day"], how="outer", suffixes=("_mine", "_engine"), indicator=True)
    b = m[m._merge == "both"]
    print("engine trades", len(t), "mine", len(mine), "matched", len(b), "engine only", int((m._merge == "right_only").sum()),
          "mine only", int((m._merge == "left_only").sum()))
    print("mean R engine", round(float(t.r.mean()), 4), "mine", round(float(mine.r.mean()), 4),
          "| matched: max |R diff|", round(float((b.r_mine - b.r_engine).abs().max()), 4),
          "median", round(float((b.r_mine - b.r_engine).abs().median()), 5))
    print(m[m._merge != "both"].head(10).to_string())
    _ = np


if __name__ == "__main__":
    main()
