"""Round 14 W1 task 3, F3 RSL: relative-strength leaders in an IDX bear through the official engine (specs/rsl-*.yaml),
every stock, 1x and 2x, with the two controls of PREREG.md run through the same engine and exits:
(a) random bear-regime bars of the same stock, as many as it traded; (b) each signal day on a random other stock that
was eligible and did not signal. The control spec = the version's spec with its long rules cut to `regime("idx") < 0`
(plus the universe rules), its long_entry masked to the drawn bars (engine.build_signals wrapped in this process only).

  .venv/bin/python scripts/research/round14/w1_idx_bear/rsl.py [--draws 5] [--workers 4]
Writes out/rsl_trades.parquet, out/rsl_controls.json.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import regime_table as RT  # noqa: E402

VERSIONS = ["rsl-m10-e1", "rsl-m10-e2", "rsl-m30-e1", "rsl-m30-e2"]
MASK: dict[str, np.ndarray | None] = {"m": None}


def _init() -> None:
    C.prime_regime()
    from edgewise.backtest import engine
    orig = engine.build_signals

    def masked(spec, df):
        sig = orig(spec, df)
        if MASK["m"] is not None:
            sig["long_entry"] = sig["long_entry"].to_numpy(bool) & MASK["m"]
        return sig
    engine.build_signals = masked


@lru_cache(maxsize=8)
def spec(stem: str):
    from edgewise.strategies.spec import load_spec
    return load_spec(HERE / "specs" / f"{stem}.yaml")


@lru_cache(maxsize=8)
def control_spec(stem: str):
    s = spec(stem)
    return dataclasses.replace(s, long=dataclasses.replace(s.long, rules=['regime("idx") < 0']))


def job_rule(sym: str):
    MASK["m"] = None
    return RT.run_stock(sym, C.panel()[sym], VERSIONS, spec_override=spec)


def job_elig(sym: str):
    """Days (as day numbers) where the control spec's entry is true: bear regime and the live universe."""
    from edgewise.backtest import batch, pumps
    from edgewise.strategies.spec import build_signals
    d = C.panel()[sym]
    df = RT.stock_frame(sym, d)
    if len(df) < batch.MIN_BARS:
        return sym, np.array([], int)
    s = batch.stock_spec(control_spec(VERSIONS[0]), RT.MODE, sym, RT.CAP, [*pumps.filter_rules("idx", 1), RT.FLOOR],
                         RT.SOFT)
    MASK["m"] = None
    le = build_signals(s, df)["long_entry"].to_numpy(bool)
    return sym, ((d.index - C.DAY0).days).to_numpy()[le]


def job_masked(a):
    stem, sym, days, per = a
    from edgewise.backtest import batch, engine, pumps
    d = C.panel()[sym]
    df = RT.stock_frame(sym, d)
    dn = ((d.index - C.DAY0).days).to_numpy()
    MASK["m"] = np.isin(dn, np.asarray(days, int))
    s = batch.stock_spec(control_spec(stem), RT.MODE, sym, RT.CAP, [*pumps.filter_rules("idx", 1), RT.FLOOR], RT.SOFT)
    try:
        t = engine.run(s, df, sym).trades
    finally:
        MASK["m"] = None
    if t.empty:
        return []
    t = t[t["reason"] != "end_of_data"]
    return [(float(r), per) for r in t["r"]]  # the mask holds days of one period only


def main(draws: int, workers: int) -> None:
    t0 = time.time()
    syms = sorted(C.panel())
    with ProcessPoolExecutor(workers, initializer=_init) as ex:
        rows, errs = [], []
        for out, e in ex.map(job_rule, syms, chunksize=4):
            rows += out
            errs += e
        tr = pd.DataFrame(rows)
        tr["regime"] = tr["sig_day"].map(C.regimes()["regime"])
        tr.to_parquet(C.OUT / "rsl_trades.parquet", index=False)
        print(f"rule trades {len(tr)}, errors {len(errs)}, regimes {tr['regime'].value_counts().to_dict()}, "
              f"{time.time() - t0:.0f}s", flush=True)
        elig = dict(ex.map(job_elig, syms, chunksize=8))
        print(f"eligibility done {time.time() - t0:.0f}s", flush=True)
        by_day: dict[int, list[str]] = {}
        for s, ds in elig.items():
            for x in ds:
                by_day.setdefault(int(x), []).append(s)
        rng = np.random.default_rng(14)
        res = {}
        for stem in VERSIONS:
            t = tr[(tr["strategy"] == stem) & (tr["k"] == 1.0) & (tr["reason"] != "end_of_data")
                   & ~tr["entry_up_locked"]]
            sig_n = ((t["sig_day"] - C.DAY0).dt.days).to_numpy()
            out = {"a": {"design": [], "validation": []}, "b": {"design": [], "validation": []}}
            for _ in range(draws):
                ja = []
                for (sym, per), g in t.groupby([t["sym"], t["sig_day"] < C.SPLIT]):
                    pool = elig.get(sym, np.array([], int))
                    pool = pool[(pool < C.dnum(C.SPLIT)) == per]
                    if len(pool):
                        ja.append((stem, sym, sorted(rng.choice(pool, size=min(len(g), len(pool)), replace=False)),
                                   bool(per)))
                jb: dict[tuple[str, bool], list[int]] = {}
                for sym, dn in zip(t["sym"], sig_n, strict=True):
                    signalled = set(t.loc[sig_n == dn, "sym"])
                    others = [s for s in by_day.get(int(dn), []) if s not in signalled]
                    if others:
                        jb.setdefault((str(rng.choice(others)), int(dn) < C.dnum(C.SPLIT)), []).append(int(dn))
                jbl = [(stem, s, ds, per) for (s, per), ds in jb.items()]
                for key, jobs in (("a", ja), ("b", jbl)):
                    rs = [x for lst in ex.map(job_masked, jobs, chunksize=4) for x in lst]
                    for per, flag in (("design", True), ("validation", False)):
                        v = [r for r, g in rs if g == flag]
                        out[key][per].append(float(np.mean(v)) if v else float("nan"))
            res[stem] = {k: {p: round(float(np.nanmean(v)), 4) if v else None for p, v in d.items()}
                         for k, d in out.items()}
            print(stem, res[stem], f"{time.time() - t0:.0f}s", flush=True)
    (C.OUT / "rsl_controls.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=5)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    main(a.draws, a.workers)
