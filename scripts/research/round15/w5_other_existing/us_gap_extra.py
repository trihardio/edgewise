"""D7: gap drift time stops 60 and 90 bars (E3, E4): all Nasdaq-100 stocks, gate 'all', k 1 and 2 -> out/us_gap_extra.pkl"""
from __future__ import annotations

import copy
import sys
from multiprocessing import Pool
from pathlib import Path

import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import us_run as U  # noqa: E402
from edgewise.backtest import batch  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402

STOPS = {"E3": 60, "E4": 90}


def init() -> None:
    base = yaml.safe_load((C.ROOT / "strategies/nasdaq-gap-drift.yaml").read_text())
    specs = {}
    for v, n in STOPS.items():
        d = copy.deepcopy(base)
        d["exit"] = {**d["exit"], "time_stop_bars": n}
        p = U.SPECDIR / f"nasdaq-gap-drift-{v}.yaml"
        p.write_text(yaml.safe_dump(d, sort_keys=False))
        specs[("gap-drift", v)] = load_spec(p)
    U.G["specs"] = specs
    U.G["lab"] = C.spy_label()
    from edgewise.backtest import pumps
    U.G["rules"] = pumps.filter_rules("us", 1)
    U.SUBSETS[:] = [("all",)]


if __name__ == "__main__":
    syms = [s.split(":")[1] for s, _ in batch.universe_rows("ndx100")]
    with Pool(7, initializer=init) as p:
        res = p.map(U.work, syms, chunksize=2)
    t = pd.concat([x for r in res for x in r], ignore_index=True)
    t.to_pickle(C.OUT / "us_gap_extra.pkl")
    print("rows", len(t))
