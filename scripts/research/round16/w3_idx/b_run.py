"""Part B (PREREG.md): faster regime-turn labels on the live daily book. The 7 daily rules (their YAMLs carry
`regime("idx") > 0`) through round 14 W1's `regime_table.run_stock` (Rp 5 bn floor, pump filter, swing caps), with
`regime("idx")` pinned to the shared label (G2) or to +1 on bull-or-turn sessions, -1 otherwise (B1-B3).

  .venv/bin/python scripts/research/round16/w3_idx/b_run.py [--workers 4]
Writes out/b_trades.parquet, out/b_labels.parquet.
"""
from __future__ import annotations

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import w3common as K

C = K.C
sys.path.insert(0, str(K.W1))
import regime_table as RT  # noqa: E402

BOOK = list(RT.STRATS)
G: dict = {}


def b1_ftd(c: pd.Series) -> pd.Series:
    """O'Neil follow-through, price only: rally attempt = first up close after a 20-session closing low; FTD = a close
    up >= 1.2% on attempt day 4-10 with the attempt low unbroken; on from the FTD until a close below that low or 60
    sessions."""
    x = c.to_numpy(float)
    low20 = (c <= c.rolling(20).min()).to_numpy()
    on = np.zeros(len(x), bool)
    att_low, day, active = np.nan, 0, False
    on_until, turn_low = -1, np.nan
    for i in range(1, len(x)):
        if low20[i]:
            att_low, day, active = x[i], 0, False
        elif np.isfinite(att_low) and x[i] < att_low:
            att_low, day, active = x[i], 0, False
        elif not active and np.isfinite(att_low) and x[i] > x[i - 1]:
            active, day = True, 1
        elif active:
            day += 1
            if 4 <= day <= 10 and x[i] / x[i - 1] - 1 >= 0.012:
                on_until, turn_low = i + 59, att_low
                active = False
        if i <= on_until and x[i] >= turn_low:
            on[i] = True
        elif i <= on_until:
            on_until = -1
    return pd.Series(on, index=c.index)


def b2_thrust(c: pd.Series, a20: pd.Series) -> pd.Series:
    """above20 from <= 0.25 to >= 0.60 within 10 sessions; on 60 sessions or until IHSG closes below its close on the
    session of the window's low reading."""
    a = a20.reindex(c.index).to_numpy(float)
    x = c.to_numpy(float)
    on = np.zeros(len(x), bool)
    until, floor = -1, np.nan
    for i in range(10, len(x)):
        w_ = a[i - 9:i + 1]
        if np.isfinite(a[i]) and a[i] >= 0.60 and np.nanmin(w_) <= 0.25 and i > until:
            j = i - 9 + int(np.nanargmin(w_))
            until, floor = i + 59, x[j]
        if i <= until and x[i] >= floor:
            on[i] = True
        elif i <= until:
            until = -1
    return pd.Series(on, index=c.index)


def b3_washout(c: pd.Series) -> pd.Series:
    """IHSG >= 15% under its 252-session closing high at some session of the last 60, then two closes above SMA50;
    on while the close stays above SMA50."""
    dd = c / c.rolling(252, min_periods=252).max() - 1
    washed = (dd.rolling(60, min_periods=1).min() <= -0.15).to_numpy()
    above = (c > c.rolling(50).mean()).to_numpy()
    on = np.zeros(len(c), bool)
    for i in range(1, len(c)):
        if above[i] and (on[i - 1] or (washed[i] and above[i - 1])):
            on[i] = True
    return pd.Series(on, index=c.index)


def labels() -> pd.DataFrame:
    r = K.idx_regimes()
    c = r["close"].astype(float)
    std = r["regime"].map({"bull": 1.0, "mixed": 0.0, "bear": -1.0})
    br = pd.read_csv(K.ROOT / "data/cache/breadth_idx.csv", index_col=0, parse_dates=True)["above20"]
    br.index = br.index.normalize()
    turns = {"B1": b1_ftd(c), "B2": b2_thrust(c, br), "B3": b3_washout(c)}
    out = pd.DataFrame({"close": c, "std": std})
    for k, t in turns.items():
        out[f"{k}_on"] = t
        out[k] = np.where((std == 1.0) | t, 1.0, -1.0)
        out.loc[std.isna(), k] = np.nan
    return out


def _init(version: str) -> None:
    K.prime()
    if version != "G2":
        lab = pd.read_parquet(K.OUT / "b_labels.parquet")[version]
        K.pin_series(lab)
    G["v"] = version


def job(sym: str) -> tuple[list[dict], list[str]]:
    rows, errs = RT.run_stock(sym, C.panel()[sym], BOOK)
    for r in rows:
        r["version"] = G["v"]
    return rows, errs


def main(workers: int) -> None:
    lab = labels()
    lab.to_parquet(K.OUT / "b_labels.parquet")
    print({k: int(lab[f"{k}_on"].sum()) for k in ("B1", "B2", "B3")},
          {k: int(((lab[k] == 1) & (lab["std"] != 1)).sum()) for k in ("B1", "B2", "B3")})
    syms = sorted(C.panel())
    allrows = []
    for v in ("G2", "B1", "B2", "B3"):
        t0 = time.time()
        rows, errs = [], []
        with ProcessPoolExecutor(workers, initializer=_init, initargs=(v,)) as ex:
            for r, e in ex.map(job, syms, chunksize=4):
                rows += r
                errs += e
        allrows += rows
        print(f"{v}: {len(rows)} trades, {len(errs)} errors, {time.time() - t0:.0f}s", flush=True)
    pd.DataFrame(allrows).to_parquet(K.OUT / "b_trades.parquet", index=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    main(ap.parse_args().workers)
