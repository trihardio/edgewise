"""Round 14.5 A: the daily book versions through the official engine (PREREG.md). Reuses W1's `regime_table.run_stock`
unchanged (engine.run on batch.stock_spec with the live universe rules) and W1's panel cache; adds each version's
gate to the long entry rules and, for X1/X2, an `or` clause to the rule's own exit_when. `regime("idx")` is pinned per
job to the shared label or to the version's variant label (no network).

  .venv/bin/python scripts/research/round14_5/a_idx/run_engine.py [VERSION ...] [--workers 6]
Writes out/trades_<VERSION>.parquet (only the rules the version changes; book.py takes the rest from BASE).
"""
from __future__ import annotations

import argparse
import dataclasses
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
W1 = HERE.parents[1] / "round14" / "w1_idx_bear"
sys.path.insert(0, str(W1))
import common as C  # noqa: E402
import regime_table as RT  # noqa: E402

OUT = HERE / "out"
BOOK = list(RT.STRATS)  # v10, Alt v4, Calm v5, Elliott v11, Near-High Squeeze, Turtle, Foreign Accumulation
NO_FILTER = BOOK[:4]    # the four rules without a breadth or regime filter
NOT_BEAR, BULL = 'regime("idx") >= 0', 'regime("idx") > 0'

# version -> (label, {stem: extra entry rules}, exit clause or None)
VERSIONS: dict[str, tuple[str, dict[str, list[str]], str | None]] = {
    "BASE": ("std", {s: [] for s in BOOK}, None),
    "G1": ("std", {s: [NOT_BEAR] for s in BOOK}, None),                       # = W1-BEAR-OFF
    "W1-ALL-OFF": ("std", {**{s: [BULL] for s in BOOK[:5]}, BOOK[5]: [NOT_BEAR]}, None),  # Foreign Accumulation removed
    "G2": ("std", {s: [BULL] for s in BOOK}, None),
    "G3-FAST": ("fast", {s: [NOT_BEAR] for s in BOOK}, None),
    "G4-DD15": ("dd15", {s: [NOT_BEAR] for s in BOOK}, None),
    "G5-DD20": ("dd20", {s: [NOT_BEAR] for s in BOOK}, None),
    "G6-B50": ("std", {s: ["breadth(50) > 0.5"] for s in NO_FILTER}, None),
    "G7-B40": ("std", {s: ["breadth(50) > 0.4"] for s in NO_FILTER}, None),
    "X1": ("std", {s: [NOT_BEAR] for s in BOOK}, 'regime("idx") < 0'),
    "X2": ("fast", {s: [NOT_BEAR] for s in BOOK}, 'regime("idx") < 0'),
    "D1": ("std", {s: [NOT_BEAR, 'lowest(regime("idx"), 20) >= 0'] for s in BOOK}, None),
}


@lru_cache(maxsize=1)
def labels() -> dict[str, pd.Series]:
    """+1 / 0 / -1 by naive session date. std = the shared round 14 label; variants are two-state (+1 allowed, -1
    blocked), NaN while their averages do not exist yet."""
    r = C.regimes()
    c = r["close"].astype(float)
    std = r["regime"].map({"bull": 1.0, "mixed": 0.0, "bear": -1.0})
    s20, s50 = c.rolling(20).mean(), c.rolling(50).mean()
    fast = pd.Series(1.0, index=c.index).where(~((c < s50) & (s20 < s50)), -1.0).where(s50.notna())
    hi = c.rolling(252, min_periods=252).max()
    dd = c / hi - 1
    out = {"std": std, "fast": fast}
    for k, cut in (("dd15", -0.15), ("dd20", -0.20)):
        out[k] = pd.Series(1.0, index=c.index).where(~(dd < cut), -1.0).where(hi.notna())
    return out


def pin(label: str) -> None:
    from edgewise.data import regime as rg
    rg._MEMO["idx"] = (labels()[label], time.monotonic() + 1e9)


def _init() -> None:
    C.prime_regime()


def job(a: tuple[str, str]) -> tuple[list[dict], list[str]]:
    version, sym = a
    label, extras, exit_or = VERSIONS[version]
    pin(label)

    def override(stem: str):
        s = RT._spec(stem)
        if exit_or is None:
            return s
        own = s.exit.get("exit_when")
        return dataclasses.replace(s, exit={**s.exit, "exit_when": f"({own}) or {exit_or}" if own else exit_or})

    rows, errs = [], []
    groups: dict[tuple[str, ...], list[str]] = {}
    for stem, ex in extras.items():
        groups.setdefault(tuple(ex), []).append(stem)
    for ex, stems in groups.items():
        r, e = RT.run_stock(sym, C.panel()[sym], stems, extra=list(ex), spec_override=override)
        rows += r
        errs += e
    for r in rows:
        r["version"] = version
    return rows, errs


def main(versions: list[str], workers: int) -> None:
    OUT.mkdir(exist_ok=True)
    syms = sorted(C.panel())
    with ProcessPoolExecutor(workers, initializer=_init) as ex:
        for v in versions:
            t0 = time.time()
            rows, errs = [], []
            for r, e in ex.map(job, [(v, s) for s in syms], chunksize=4):
                rows += r
                errs += e
            df = pd.DataFrame(rows)
            df.to_parquet(OUT / f"trades_{v}.parquet", index=False)
            (OUT / f"errors_{v}.txt").write_text("\n".join(errs))
            print(f"{v}: {len(df)} trades, {len(errs)} errors, {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("versions", nargs="*", default=list(VERSIONS))
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    main(a.versions, a.workers)
