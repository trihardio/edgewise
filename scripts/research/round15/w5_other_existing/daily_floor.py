"""IDX daily book as wired (G2 gates in the YAMLs) at different liquidity floors, official engine, W1's panel and
`regime_table.run_stock` unchanged except the floor rule and the batch filter's own floor (PREREG L0-L3 + the 5 bn base).

usage: daily_floor.py FLOOR_RP [--workers 6] [--limit N]    -> out/daily_floor_<FLOOR_RP>.parquet
FLOOR_RP is Rp per session, 20-session mean of close x volume (1e8, 1e9, 2e9, 5e9, 1e10). One engine run, 7 rules."""
from __future__ import annotations

import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
W1 = ROOT / "scripts/research/round14/w1_idx_bear"
sys.path.insert(0, str(W1))
sys.path.insert(0, str(ROOT / "src"))
import regime_table as RT  # noqa: E402  (imports W1's `common` as `common`)

C1 = sys.modules["common"]
OUT = HERE / "out"
STATE: dict = {}


def init(floor: float) -> None:
    import time as _t

    from edgewise.backtest import pumps
    from edgewise.data import regime as rg
    d = pd.read_csv(ROOT / "scripts/research/round14/regimes_idx.csv", index_col=0, parse_dates=True)
    d.index = d.index.tz_convert(None).normalize()
    rg._MEMO["idx"] = (d["close"].astype(float), _t.monotonic() + 1e9)  # current regime.py memoizes CLOSES
    base = pumps.config

    def cfg(market: str) -> dict:
        c = dict(base(market))
        if market == "idx":
            c["min_value_20d"] = None  # the floor under test replaces the batch filter's own Rp 1 bn
        return c

    pumps.config = cfg
    RT.FLOOR = f"sma(close * volume, 20) >= {floor:g}"
    STATE["floor"] = floor


def job(sym: str) -> tuple[list[dict], list[str]]:
    return RT.run_stock(sym, C1.panel()[sym], RT.STRATS)


if __name__ == "__main__":
    floor = float(sys.argv[1])
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 6
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    syms = sorted(C1.panel())[: limit or None]
    t0 = time.time()
    rows, errs = [], []
    with ProcessPoolExecutor(workers, initializer=init, initargs=(floor,)) as ex:
        for out, e in ex.map(job, syms, chunksize=4):
            rows += out
            errs += e
    df = pd.DataFrame(rows)
    tag = f"{floor:g}" + (f"_test{limit}" if limit else "")
    df.to_parquet(OUT / f"daily_floor_{tag}.parquet", index=False)
    print(f"floor {floor:g}: {len(syms)} stocks, {len(df)} trades, {len(errs)} errors, {time.time() - t0:.0f}s", flush=True)
