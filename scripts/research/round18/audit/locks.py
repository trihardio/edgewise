"""Fills the exchange would not have given: entries on a bar locked limit-up, exits on a bar locked limit-down. Writes locks.csv."""
import warnings; warnings.filterwarnings("ignore")
from pathlib import Path
import pandas as pd
H = Path(__file__).resolve().parent
rows = []
for f in sorted((H / "cache/runs").glob("idx-*__*tick.parquet")):
    if "intraday" in f.name: continue
    d = pd.read_parquet(f); d = d[d.x == 1]; o = d[d.entry_time >= d.cut]
    flat_e = (o.e_open == o.e_high) & (o.e_high == o.e_low)
    up = flat_e & (o.e_open >= 1.065 * o.prev_close)
    flat_x = (o.x_open == o.x_high) & (o.x_high == o.x_low)
    dn = flat_x & (o.x_open <= 0.935 * o.x_prev) & (o.reason != "end_of_data")
    # any entry whose open already sits at +19% or more (the limit is 20-35%): almost no offers left
    near = o.e_open >= 1.19 * o.prev_close
    rows.append({"slug": f.stem.split("__")[0], "n": len(o), "locked_up_entries": int(up.sum()), "their_sum_r": round(o.r[up].sum(), 1), "open_ge_19pct": int(near.sum()), "locked_down_exits": int(dn.sum()),
                 "exp": round(o.r.mean(), 3), "exp_without_up": round(o.r[~up].mean(), 3), "flat_entry_any": int(flat_e.sum()), "flat_exit_any": int(flat_x.sum()),
                 "stop_under_3_ticks": int((((o.entry - o.stop).abs()) < 3 * o.entry.map(lambda p: 1 if p < 200 else 2 if p < 500 else 5 if p < 2000 else 10 if p < 5000 else 25)).sum())})
r = pd.DataFrame(rows); r.to_csv(H / "locks.csv", index=False); print(r.to_string(index=False))
