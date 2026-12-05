"""Baseline: the parent files as they are, PIT top 40, training window (entries to 2022-03-28 = 2022-08-01 minus the
126-day hold cap). Harness check: v3's per-year expectancy 2019-2021 must equal round 2's PIT table (-0.21, +2.37,
+0.47; vault/30-Research/2026-11-28 ..., section 4)."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
import json
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
import common as C
import search as S

FILES = {"v3": ("strategies/crypto-trend-donchian-v3.yaml", False), "v7": ("strategies/crypto-trend-donchian-v7.yaml", True),
         "v1": ("strategies/crypto-trend-donchian.yaml", False), "squeeze": ("strategies/crypto-squeeze-breakout.yaml", False)}


def one(a):
    path, sym, ltf = a
    return S.run_spec_coin(C.ROOT / path, sym, 1.0, ltf)


if __name__ == "__main__":
    mem = C.members(40)
    syms = C.ever(mem)
    for name, (path, ltf) in FILES.items():
        f = C.OUT / f"baseline_{name}.parquet"
        if f.exists():
            t = pd.read_parquet(f)
        else:
            with ProcessPoolExecutor(3) as ex:
                parts = [p for p in ex.map(one, [(path, s, ltf) for s in syms], chunksize=4) if not p.empty]
            t = pd.concat(parts, ignore_index=True)
            t = t[C.member_mask(t, mem).to_numpy()].reset_index(drop=True)
            t.to_parquet(f)
        tr = S.window(t, "train", {})
        st = C.r_stats(tr["r"].to_numpy())
        tt, nd = C.t_by_day(tr)
        rec = {"name": name, "file": path, **st, "t_day": round(tt, 2), "days": nd, "coins": int(tr.symbol.nunique()),
               "per_yr": round(len(tr) / ((S.train_end({}) - pd.Timestamp("2017-08-17", tz="UTC")).days / 365.25), 1),
               "years": {y: (len(g), round(g.mean(), 3)) for y, g in tr.groupby(tr.entry_time.dt.year)["r"]}}
        C.log(rec, "baseline.jsonl")
        print(json.dumps(rec, default=str))
