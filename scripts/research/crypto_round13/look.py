"""Round 13 W4: the ONE holdout look per finalist named in looks.json (M1-M4), the controls, the pass rule
(PREREG.md "Holdout pass rule"), and the forward sample (2026-11-28 on, reported apart).

  .venv/bin/python -I scripts/research/crypto_round13/look.py M2:fade...   (cell name exactly as in looks.json)
Refuses any cell that looks.json does not name, and any cell already looked at (looks.json "done").
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import families as F  # noqa: E402
import run as RUN  # noqa: E402
from lib import OUT, SYMS, Bars, boot5, by_year, months_in, run_trades, stats, to_min, win  # noqa: E402

N_DRAW = 1000
RNG = np.random.default_rng(1313)


def pool_draws(finalist: pd.DataFrame, pool: pd.DataFrame) -> dict:
    """95th percentile of the mean R of N_DRAW control samples, matching the finalist's count per symbol."""
    if pool.empty:
        return {"p95": float("nan"), "pool": 0}
    means = np.zeros(N_DRAW)
    for s in SYMS:
        n = int((finalist["sym"] == s).sum())
        p = pool.loc[pool["sym"] == s, "R"].to_numpy(float)
        if n == 0 or len(p) == 0:
            continue
        k = RNG.integers(0, len(p), size=(N_DRAW, n)) if len(p) < 2 * n else np.argsort(RNG.random((N_DRAW, len(p))), axis=1)[:, :n]
        means += p[k].sum(1)
    means /= len(finalist)
    return {"p95": float(np.percentile(means, 95)), "pool": int(len(pool)), "pool_meanR": float(pool["R"].mean()),
            "p_value": float((means >= finalist["R"].mean()).mean())}


def trades(fam: str, cell: dict, bars: dict, rows_fn, lo: int, hi: int, overlap: bool = False) -> pd.DataFrame:
    out = []
    for s in SYMS:
        p = pd.DataFrame(rows_fn(bars[s]))
        if p.empty:
            continue
        p = p[(p["m_entry"] >= lo) & (p["m_entry"] < hi)]
        if p.empty:
            continue
        t = run_trades(bars[s], p, 1.0, overlap)
        if not t.empty:
            out.append(t)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def controls(fam: str, cell: dict, bars: dict, lo: int, hi: int, fin: pd.DataFrame) -> dict:
    span = hi - lo
    out = {}
    if fam == "M1":
        def rnd(b):
            return F.m1_rows(b, list(RNG.integers(lo, hi, 4000)), cell)
        ev = F.events()
        sh, kinds = F.m1_shifted_times(ev)
        out["a_random_minutes"] = pool_draws(fin, trades(fam, cell, bars, rnd, lo, hi, True))
        out["b_shifted_clock"] = pool_draws(fin, trades(fam, cell, bars, lambda b: F.m1_rows(b, sh, cell, kinds), lo, hi, True))
    elif fam == "M2":
        st = list(RNG.integers(lo, hi - 49 * 60, 6000))
        spans = [(int(s), int(s) + 49 * 60) for s in st]
        out["a_random_49h"] = pool_draws(fin, trades(fam, cell, bars, lambda b: F.m2_rows(b, spans, cell), lo, hi, True))
        tt = F.m2_tue_thu()
        out["b_tue_thu"] = pool_draws(fin, trades(fam, cell, bars, lambda b: F.m2_rows(b, tt, cell), lo, hi, True))
    elif fam == "M3":
        days = F.nyse_days()
        res_l, res_s, sig = [], [], []
        for s in SYMS:
            rows = pd.DataFrame(F.m3_rows(bars[s], days, cell))
            rows = rows[(rows["m_entry"] >= lo) & (rows["m_entry"] < hi)]
            L = run_trades(bars[s], rows.assign(side=1), 1.0, True)
            S = run_trades(bars[s], rows.assign(side=-1), 1.0, True)
            m = L[["entry_time", "R"]].merge(S[["entry_time", "R"]], on="entry_time", suffixes=("_l", "_s"))
            m = m.merge(run_trades(bars[s], rows, 1.0, True)[["entry_time", "side"]], on="entry_time")
            res_l.append(m["R_l"].to_numpy()), res_s.append(m["R_s"].to_numpy()), sig.append(m["side"].to_numpy())
        means = []
        for _ in range(N_DRAW):
            tot, n = 0.0, 0
            for rl, rs, sg in zip(res_l, res_s, sig):
                p = RNG.permutation(sg)
                tot += np.where(p > 0, rl, rs).sum()
                n += len(sg)
            means.append(tot / n)
        out["a_shuffled_signals"] = {"p95": float(np.percentile(means, 95)), "p_value": float((np.asarray(means) >= fin["R"].mean()).mean())}
        sh = trades(fam, cell, bars, lambda b: F.m3_rows(b, days, cell, shift_h=6), lo, hi)
        g = sh.groupby(sh["entry_time"].dt.floor("D"))["R"].agg(["sum", "count"])
        k = RNG.integers(0, len(g), size=(N_DRAW, len(g)))
        bm = g["sum"].to_numpy()[k].sum(1) / g["count"].to_numpy()[k].sum(1)
        out["b_shift_6h"] = {"p95": float(np.percentile(bm, 95)), "meanR": float(sh["R"].mean()), "n": int(len(sh)),
                             "p_value": float((bm >= fin["R"].mean()).mean())}
    elif fam == "M4":
        st = F.stamps(hours=(4, 12, 20))
        out["a_non_stamp_hours"] = pool_draws(fin, trades(fam, cell, bars, lambda b: F.m4_rows(b, st, cell), lo, hi, True))
        rnd = list(RNG.integers(lo, hi, 20000))
        out["b_random_minutes"] = pool_draws(fin, trades(fam, cell, bars, lambda b: F.m4_rows(b, rnd, cell), lo, hi, True))
    _ = span
    return out


def verdict(fam: str, h: dict, yrs: dict, hold_no_best_year: float, ctrl: dict) -> dict:
    c = {"1_mean_and_boot5": h["meanR"] > 0 and h["boot5"] > 0, "2_t_2.5": h["t"] >= 2.5, "3_pf_1.3": h["pf"] >= 1.3,
         "4_n_100": h["n"] >= 100, "5_2x_costs": h.get("meanR2", -1) > 0,
         "6_no_top10d_and_each_coin": h["noTop10d"] > 0 and all(h.get(f"R_{s[:3]}", -1) > 0 for s in SYMS),
         "7_years": sum(1 for y in (2024, 2025, 2026) if yrs.get(y, {}).get("meanR", -1) > 0) >= 2 and hold_no_best_year > 0,
         "8_controls": all(h["meanR"] > v["p95"] for v in ctrl.values())}
    c["PASS"] = all(c.values())
    return c


def main(name: str) -> None:
    looks = json.loads((OUT / "looks.json").read_text())
    entry = next((x for x in looks["finalists"] if x["cell"] == name), None)
    if entry is None:
        raise SystemExit(f"refused: {name} is not named in looks.json")
    if entry.get("done"):
        raise SystemExit(f"refused: {name} already looked at {entry['done']}")
    fam = name.split(":")[0]
    cell = entry["cell_dict"]
    bars = {s: Bars(s) for s in SYMS}
    ctx = RUN.context([fam])
    lo, hi = (to_min(x) for x in win("holdout"))
    h = RUN.trades_for(fam, cell, bars, ctx, lo, hi)
    hs = stats(h, months_in("holdout"))
    v = RUN.trades_for(fam, cell, bars, ctx, *(to_min(x) for x in win("validation")))
    vh = pd.concat([v, h], ignore_index=True)
    yrs = by_year(vh)
    hy = h.groupby(h["entry_time"].dt.year)["R"].sum()
    hold_no_best_year = float(h.loc[h["entry_time"].dt.year != hy.idxmax(), "R"].mean()) if len(hy) > 1 else float("nan")
    ctrl = controls(fam, cell, bars, lo, hi, h)
    fw = RUN.trades_for(fam, cell, bars, ctx, *(to_min(x) for x in win("forward")))
    out = {"cell": name, "holdout": hs, "holdout_by_year": by_year(h), "val_plus_holdout_by_year": yrs,
           "holdout_without_best_year": hold_no_best_year, "controls": ctrl,
           "verdict": verdict(fam, hs, yrs, hold_no_best_year, ctrl),
           "forward": stats(fw, months_in("forward")) if not fw.empty else {"n": 0},
           "forward_trades": fw[["entry_time", "sym", "side", "why", "R"]].astype(str).to_dict("records") if not fw.empty else []}
    h.to_parquet(OUT / "trades" / f"holdout-{name.replace(':', '_').replace(',', '_')}.parquet")
    safe = name.replace(":", "_").replace(",", "_").replace("=", "")
    (OUT / f"look_{safe}.json").write_text(json.dumps(out, indent=1, default=str))
    entry["done"] = pd.Timestamp.now(tz="UTC").isoformat()
    (OUT / "looks.json").write_text(json.dumps(looks, indent=1))
    print(json.dumps({k: out[k] for k in ("cell", "verdict")}, default=str))
    print({k: (round(x, 3) if isinstance(x, float) else x) for k, x in hs.items() if k not in ("why",)})


if __name__ == "__main__":
    main(sys.argv[1])
