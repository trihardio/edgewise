"""Part A step 4: run the 8 frozen specs on every stock that is ever in universe A or B, in one window, at 1x and 2x costs.

usage: python run_trades.py replay|design     -> OUT/trades_<window>.pkl
Each trade row carries: strat, uni (A|B), k (cost multiple), code, signal bar time, entry/exit, r, pnl, pct, bars,
reason, flags (jump span, within 60 sessions after a jump, entry bar locked at ARA, exit bar locked at ARB).
"""
from __future__ import annotations

import pickle
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

import w1_common as w
from edgewise.screener.hunt import idx_tick

G: dict = {}
KEEP = ["entry_time", "exit_time", "entry", "exit", "stop", "qty", "pnl", "r", "bars", "reason", "score", "mfe_r",
        "mae_r", "pct"]


def init(window: str) -> None:
    G["window"] = window
    G["U"] = pickle.load(open(w.OUT / "universe.pkl", "rb"))[window]
    G["specs"] = {s: w.spec_of(s) for s in w.STRATS}


def ara_arb(pc: np.ndarray, window: str) -> tuple[np.ndarray, np.ndarray]:
    """Upper and lower auto-rejection prices on the tick grid for previous closes `pc` (bands: 35% to Rp 200, 25% to
    5,000, 20% above; ARB 7%, the regime of both windows' config/BEI SK Kep-00023/BEI/03-2020)."""
    pct = np.where(pc <= 200, 0.35, np.where(pc <= 5000, 0.25, 0.20))
    up, dn = pc * (1 + pct), pc * (1 - 0.07)
    tu = np.array([idx_tick(x) if np.isfinite(x) and x > 0 else np.nan for x in up])
    td = np.array([idx_tick(x) if np.isfinite(x) and x > 0 else np.nan for x in dn])
    return np.floor(up / tu) * tu, np.ceil(dn / td) * td


def prev_close(df: pd.DataFrame) -> np.ndarray:
    day = w.local_day(df.index)
    last = df["close"].groupby(day).last()
    return last.shift(1).reindex(day).to_numpy()


def work(code: str) -> list[pd.DataFrame]:
    window, U = G["window"], G["U"]
    df = w.bars(window, code)
    if len(df) < w.batch.MIN_BARS:
        return []
    masks = {u: (w.member_mask(df, U[key][code]) if code in U[key].columns else np.zeros(len(df), bool))
             for u, key in (("A", "top60"), ("B", "floor"))}
    if not any(m.any() for m in masks.values()):
        return []
    jd = {pd.Timestamp(d).tz_localize(None) if pd.Timestamp(d).tzinfo else pd.Timestamp(d) for d in w.jump_days(df)}
    days = w.local_day(df.index)
    sess = pd.Index(sorted(set(days)))
    pc = prev_close(df)
    up, dn = ara_arb(pc, window)
    flat = (df["open"] == df["high"]) & (df["high"] == df["low"])
    lock_up = (flat & (df["open"].to_numpy() >= up)).to_numpy()
    lock_dn = (flat & (df["open"].to_numpy() <= dn)).to_numpy()
    out = []
    for s, spec in G["specs"].items():
        ss, per_day = w.stock_run_spec(spec, df, code)
        sig = w.base_signals(ss, df)
        for u, m in masks.items():
            if not m.any():
                continue
            for k in (1.0, 2.0):
                t = w.trades_frame(w.run_gated(ss, df, code, sig, m, cost_k=k), code)
                if t.empty:
                    continue
                gi = df.index.get_indexer(t["entry_time"])
                xi = df.index.get_indexer(t["exit_time"])
                t = t[KEEP + ["code"]].copy()
                t["sig_time"] = df.index[gi - 1]
                ed, xd = days[gi], days[xi]
                t["entry_day"], t["exit_day"] = ed, xd
                t["jump_span"] = [any(a <= j <= b for j in jd) for a, b in zip(ed, xd)]
                t["post_jump"] = [any(j <= a and sess.searchsorted(a) - sess.searchsorted(j) <= 60 for j in jd) for a in ed]
                t["lock_entry"] = lock_up[gi]
                t["lock_exit"] = lock_dn[xi]
                t["exit_shifted"] = False
                t["r0"], t["pnl0"] = t["r"], t["pnl"]
                cc = w.engine.Costs.from_spec(ss)
                cc = cc.scaled(k) if k != 1.0 else cc
                opn = df["open"].to_numpy(float)
                for ix, (row_i, x0) in enumerate(zip(t.index, xi)):
                    if not lock_dn[x0]:
                        continue
                    nxt = np.flatnonzero(~lock_dn[x0 + 1:])
                    if not len(nxt):
                        continue  # no later unlocked bar in the data: leave as the engine had it
                    j = x0 + 1 + int(nxt[0])
                    fill = opn[j] * (1 - cc.slip(opn[j]))
                    q, e, stp = float(t.at[row_i, "qty"]), float(t.at[row_i, "entry"]), float(t.at[row_i, "stop"])
                    pnl = q * (fill - e) - e * q * cc.buy_fee_pct / 100 - fill * q * cc.sell_fee_pct / 100
                    t.at[row_i, "pnl"], t.at[row_i, "r"] = pnl, pnl / ((e - stp) * q)
                    t.at[row_i, "pct"] = 100 * pnl / (e * q)
                    t.at[row_i, "exit"], t.at[row_i, "exit_time"] = fill, df.index[j]
                    t.at[row_i, "exit_day"], t.at[row_i, "exit_shifted"] = days[j], True
                    t.at[row_i, "bars"] = j - gi[ix] + 1
                t["strat"], t["uni"], t["k"], t["per_day"] = s, u, k, per_day
                out.append(t)
    return out


if __name__ == "__main__":
    window = sys.argv[1]
    U = pickle.load(open(w.OUT / "universe.pkl", "rb"))[window]
    ever = sorted(set(U["top60"].columns[U["top60"].any()]) | set(U["floor"].columns[U["floor"].any()]))
    print(window, "stocks to run", len(ever), flush=True)
    with Pool(7, initializer=init, initargs=(window,)) as p:
        res = p.map(work, ever, chunksize=4)
    allt = pd.concat([t for r in res for t in r], ignore_index=True)
    allt.to_pickle(w.OUT / f"trades_{window}{w.SUFFIX}.pkl")
    print(window, "rows", len(allt), allt.groupby(["uni", "k"]).size().to_dict(), flush=True)
