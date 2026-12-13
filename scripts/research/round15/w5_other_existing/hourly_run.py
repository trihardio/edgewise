"""Hourly IDX v3 rules x regime-subset gates through the official engine (W5 PREREG).

usage: hourly_run.py WINDOW [--limit N]      WINDOW = replay (Kaggle K) | design (app A)  -> out/hourly_<window>.pkl
For each universe-A stock, each of the 8 rules, each non-empty subset of {bull, mixed, bear} and k in (1, 2): the engine
run with `long_entry` ANDed with (point-in-time top-60 member) and (the bar's regime label is in the subset). The label
of a bar is the DSL's own `regime("idx")` (last session dated before the bar's day), pinned to regimes_idx.csv.
Post-processing is run_trades.py's: W1's jump / upper-lock flags, sell on a lower-limit-locked bar moved to the next open.
"""
from __future__ import annotations

import itertools
import pickle
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

W1R = C.ROOT / "scripts/research/idx_round13/w1_replay"
sys.path.insert(0, str(W1R))
import run_trades as rt  # noqa: E402  (module only: its __main__ is guarded)
import w1_common as w  # noqa: E402
from edgewise.data import regime as rg  # noqa: E402

NAMES = {1.0: "bull", 0.0: "mixed", -1.0: "bear"}
SUBSETS = [("all",)] + [tuple(s) for n in (1, 2, 3) for s in itertools.combinations(("bull", "mixed", "bear"), n)]  # "all" = unchanged rule
G: dict = {}


def init(window: str) -> None:
    C.pin_idx_regime()
    rt.init(window)
    G["window"], G["U"], G["specs"] = window, rt.G["U"], rt.G["specs"]


def work(code: str) -> list[pd.DataFrame]:
    window, U = G["window"], G["U"]
    df = w.bars(window, code)
    if len(df) < w.batch.MIN_BARS or code not in U["top60"].columns:
        return []
    member = w.member_mask(df, U["top60"][code])
    if not member.any():
        return []
    lab = rg.for_bars(df, "idx").to_numpy(float)
    labname = np.array([NAMES.get(x, "none") for x in lab])
    jd = {pd.Timestamp(d).tz_localize(None) if pd.Timestamp(d).tzinfo else pd.Timestamp(d) for d in w.jump_days(df)}
    days = w.local_day(df.index)
    pc = rt.prev_close(df)
    up, dn = rt.ara_arb(pc, window)
    flat = (df["open"] == df["high"]) & (df["high"] == df["low"])
    lock_up = (flat & (df["open"].to_numpy() >= up)).to_numpy()
    lock_dn = (flat & (df["open"].to_numpy() <= dn)).to_numpy()
    opn = df["open"].to_numpy(float)
    out = []
    for s, spec in G["specs"].items():
        ss, per_day = w.stock_run_spec(spec, df, code)
        sig = w.base_signals(ss, df)
        for sub in SUBSETS:
            m = member if sub == ("all",) else member & np.isin(labname, sub)
            if not (m & sig["long_entry"].to_numpy(bool)).any():
                continue
            for k in (1.0, 2.0):
                t = w.trades_frame(w.run_gated(ss, df, code, sig, m, cost_k=k), code)
                if t.empty:
                    continue
                gi = df.index.get_indexer(t["entry_time"])
                xi = df.index.get_indexer(t["exit_time"])
                t = t[rt.KEEP + ["code"]].copy()
                t["sig_time"] = df.index[gi - 1]
                ed, xd = days[gi], days[xi]
                t["jump_span"] = [any(a <= j <= b for j in jd) for a, b in zip(ed, xd)]
                t["lock_entry"] = lock_up[gi]
                cc = w.engine.Costs.from_spec(ss)
                cc = cc.scaled(k) if k != 1.0 else cc
                for ix, (row_i, x0) in enumerate(zip(t.index, xi)):
                    if not lock_dn[x0]:
                        continue
                    nxt = np.flatnonzero(~lock_dn[x0 + 1:])
                    if not len(nxt):
                        continue
                    j = x0 + 1 + int(nxt[0])
                    fill = opn[j] * (1 - cc.slip(opn[j]))
                    q, e, stp = float(t.at[row_i, "qty"]), float(t.at[row_i, "entry"]), float(t.at[row_i, "stop"])
                    pnl = q * (fill - e) - e * q * cc.buy_fee_pct / 100 - fill * q * cc.sell_fee_pct / 100
                    t.at[row_i, "pnl"], t.at[row_i, "r"] = pnl, pnl / ((e - stp) * q)
                    t.at[row_i, "pct"] = 100 * pnl / (e * q)
                    t.at[row_i, "exit"], t.at[row_i, "exit_time"] = fill, df.index[j]
                    t.at[row_i, "bars"] = j - gi[ix] + 1
                t["regime"] = labname[gi - 1]
                t["strat"], t["gate"], t["k"] = s, "+".join(sub), k
                out.append(t)
    return out


if __name__ == "__main__":
    window = sys.argv[1]
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    Uall = pickle.load(open(w.OUT / "universe.pkl", "rb"))[window]
    ever = sorted(Uall["top60"].columns[Uall["top60"].any()])
    if limit:
        ever = ever[:limit]
    t0 = time.time()
    print(window, "stocks", len(ever), flush=True)
    with Pool(7, initializer=init, initargs=(window,)) as p:
        res = p.map(work, ever, chunksize=2)
    allt = pd.concat([t for r in res for t in r], ignore_index=True)
    suffix = f"_test{limit}" if limit else ""
    allt.to_pickle(C.OUT / f"hourly_{window}{suffix}.pkl")
    print(window, "rows", len(allt), f"{time.time() - t0:.0f}s", flush=True)
