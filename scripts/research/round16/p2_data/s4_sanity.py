"""Task 4: bar sanity per symbol and year for every series under binance/ and bybit/ (1h and 15m) -> sanity.csv,
sanity_symbols.csv (one row per series).

Per (exchange, interval, symbol, year): bars, expected bars (first to last bar inside that year), missing bars and longest
gap, flat bars (high == low), zero opens, zero volume, OHLC violations, NaN rows, spike-and-back bars (a close-to-close
move above 50% that the next bar reverses to within 20% of the earlier close), one-way jumps above 50%.

  .venv/bin/python -I scripts/research/round16/p2_data/s4_sanity.py
"""
from __future__ import annotations

import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
STEP = {"1h": pd.Timedelta(hours=1), "15m": pd.Timedelta(minutes=15)}


def one(args: tuple[str, str, str]) -> tuple[list[dict], dict, list[dict]]:
    ex, iv, sym = args
    df = pd.read_parquet(HERE / ex / iv / f"{sym}.parquet")
    step = STEP[iv]
    idx = df.index
    o, h, lo, cl, v = (df[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
    flat = h == lo
    zero_open = ~(o > 0)
    zero_vol = ~(v > 0)
    viol = (h < lo) | (h < np.maximum(o, cl) - 1e-12 * np.abs(h)) | (lo > np.minimum(o, cl) + 1e-12 * np.abs(lo))
    nan = df[["open", "high", "low", "close"]].isna().any(axis=1).to_numpy()
    n_all = len(cl)
    with np.errstate(divide="ignore", invalid="ignore"):
        r1 = np.r_[np.nan, cl[1:] / cl[:-1] - 1]  # move into bar t
        back = np.full(n_all, np.nan)
        back[1:-1] = np.abs(cl[2:] / cl[:-2] - 1)  # |c[t+1] / c[t-1] - 1|: has bar t+1 undone the move?
    jump = np.abs(r1) > 0.5
    spike = jump & (back < 0.2)
    step_units = step / pd.Timedelta(1, unit=idx.unit)
    gap_bars = np.r_[1.0, np.diff(idx.asi8) / step_units]
    miss = np.where(gap_bars > 1, gap_bars - 1, 0)
    year = idx.year.to_numpy()
    rows = []
    for y in np.unique(year):
        m = year == y
        n = int(m.sum())
        t0, t1 = idx[m][0], idx[m][-1]
        rows.append({"exchange": ex, "interval": iv, "symbol": sym, "year": int(y), "bars": n,
                     "expected": int((t1 - t0) / step) + 1, "missing": int(miss[m].sum()),
                     "longest_gap_bars": int(miss[m].max()) if n else 0,
                     "flat": int(flat[m].sum()), "zero_open": int(zero_open[m].sum()), "zero_vol": int(zero_vol[m].sum()),
                     "ohlc_viol": int(viol[m].sum()), "nan_rows": int(nan[m].sum()),
                     "spike_back": int(spike[m].sum()), "jump50": int(jump[m].sum())})
    traded = np.flatnonzero(~zero_vol & ~flat)
    last_tr = idx[traded[-1]] if len(traded) else pd.NaT
    first_tr = idx[traded[0]] if len(traded) else pd.NaT
    lo_i, hi_i = (int(traded[0]), int(traded[-1])) if len(traded) else (0, -1)
    inside = slice(lo_i, hi_i + 1)
    sym_row = {"exchange": ex, "interval": iv, "symbol": sym, "rows": len(df), "first_bar": idx[0], "last_bar": idx[-1],
               "first_traded": first_tr, "last_traded": last_tr,
               "dead_tail_bars": int(len(df) - (traded[-1] + 1)) if len(traded) else len(df),
               "leading_untraded_bars": lo_i, "zero_vol_inside": int(zero_vol[inside].sum()), "flat_inside": int(flat[inside].sum()),
               "traded_bars": int((~zero_vol & ~flat).sum()),
               "dup_index": int(idx.duplicated().sum()), "taker_nan_share": float(df["taker"].isna().mean()),
               "median_abs_ret": float(np.nanmedian(np.abs(r1[~zero_vol & ~flat]))) if (~zero_vol & ~flat).sum() > 1 else np.nan,
               "price_range": float(cl[~zero_vol & ~flat & (cl > 0)].max() / cl[~zero_vol & ~flat & (cl > 0)].min()) if (~zero_vol & ~flat & (cl > 0)).any() else np.nan,
               "total_missing": int(miss.sum()), "longest_gap_bars": int(miss.max()),
               "flat_share": float(flat.mean()), "zero_vol_share": float(zero_vol.mean()),
               "spike_back": int(spike.sum()), "jump50": int(jump.sum())}
    spikes = [{"exchange": ex, "interval": iv, "symbol": sym, "time": idx[i], "prev_close": cl[i - 1], "close": cl[i],
               "next_close": cl[i + 1], "high": h[i], "low": lo[i], "volume": v[i]} for i in np.flatnonzero(spike)[:20]]
    return rows, sym_row, spikes


def main() -> None:
    jobs = []
    only = sys.argv[1:]  # optional: restrict to intervals, e.g. "1h"
    for ex in ("binance", "bybit"):
        for iv in only or ("1h", "15m"):
            d = HERE / ex / iv
            if d.exists():
                jobs += [(ex, iv, p.stem) for p in sorted(d.glob("*.parquet"))]
    print(len(jobs), "series", flush=True)
    rows, syms, spk = [], [], []
    with Pool(3) as pool:
        for k, (r, s, sp) in enumerate(pool.imap_unordered(one, jobs, chunksize=4), 1):
            rows += r
            syms.append(s)
            spk += sp
            if k % 200 == 0:
                print(k, flush=True)
    pd.DataFrame(rows).sort_values(["exchange", "interval", "symbol", "year"]).to_csv(HERE / "sanity.csv", index=False)
    pd.DataFrame(syms).sort_values(["exchange", "interval", "symbol"]).to_csv(HERE / "sanity_symbols.csv", index=False)
    pd.DataFrame(spk).to_csv(HERE / "spikes.csv", index=False)
    print("done", len(rows), len(syms), len(spk), flush=True)


if __name__ == "__main__":
    sys.exit(main())
