"""Crypto round 7, basis: the main session's ONE holdout look at a frozen finalist file (a short spec using basis(n)).

Protocol: vault/30-Research/2026-12-04 Crypto strategies round 7, new sources.md. Same path as engine_run.py and
crypto_round6/holdout.py: crypto_round2.run_coin (batch.stock_spec + engine.run, the app's crypto costs) at 1x and 2x,
entries in the coin's point-in-time top-N months of the window (spot volume rank, delisted coins included), graded with
crypto_round2.evaluate against the trades before the window. Window: entries --start .. --end (inclusive days); every
bar, premium hour, funding settlement and BTC bar is cut at --end + 1 day by this file's own loader (no lib.py import:
lib.py's 2024-07-01 guard stays for the search code). The research basis(n) below is lib.basis_series, copied.

Random checks (200 draws, seed 7, as round 6): a control file = the spec with its rules replaced by `close > 0` and
`basis(1) > -100` (premium known: the coins the rule could have traded) plus the rule's btc() market filter, long None.
"Any day": a control trade of the same coin entered in the window; "same day": a control trade of another member coin
entered on the same day. `any_day_unfiltered` repeats any day with the btc() filter dropped.

One look per file content (sha256), logged in data/results/research/crypto_round7/looks.json BEFORE any number is
computed; a second look is refused. --window-check runs a window ending before 2024-07-01 (refused otherwise), is not a
look and is not logged as one: it proves the path reproduces the validation numbers.

  .venv/bin/python -I scripts/research/crypto_round7/basis/holdout_look.py FILE.yaml --top 250
  .venv/bin/python -I scripts/research/crypto_round7/basis/holdout_look.py FILE.yaml --top 250 --window-check --start 2022-08-01 --end 2024-06-30
"""

from __future__ import annotations

import argparse
import hashlib
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))
import crypto_pit_data as pit  # noqa: E402
import crypto_round2 as r2  # noqa: E402
import fetch  # noqa: E402  (premium archive fetcher; imports crypto_pit_data only)

from edgewise.strategies import expr  # noqa: E402

HOLDOUT0 = pd.Timestamp("2024-07-01", tz="UTC")
OUT = ROOT / "data" / "results" / "research" / "crypto_round7"
LOOKS = OUT / "looks.json"
CUT: pd.Timestamp | None = None                  # data end (exclusive), set from --end before anything is read
DATA_START = "2017-01-01"                        # as engine_run.py: each listing from its first bar (same ATR seed)


def _cut(d):
    if d is None:
        return None
    d = d[d.index < CUT]
    assert d.empty or d.index.max() < CUT
    return d


_raw_load = pit.load
pit.load = lambda sym, tf="1d": _cut(_raw_load(sym, tf))     # run_coin and r2's btc() hook read through this


_PERPS: set[str] | None = None


def perp_of(sym: str) -> str | None:
    global _PERPS
    if _PERPS is None:
        _PERPS = set(json.loads((pit.CACHE / "perp_coin_symbols.json").read_text())) | pit.perp_symbols()
    return pit.perp_of(sym, _PERPS)


def _funding_rates(symbol: str, start: str, end: str | None):
    p = perp_of(symbol.split(":")[1].removesuffix(".P"))
    for d in ("funding_archive", "funding"):
        f = pit.CACHE / d / f"{p}.parquet"
        if p and f.exists():
            r = _cut(pd.read_parquet(f))["rate"]
            return r[r.index < pd.Timestamp(end, tz="UTC")] if end else r
    return None


expr._funding_rates = r2.expr._funding_rates = _funding_rates

# ── basis(n): copy of lib.basis_series / lib._prem_close ────────────────────────────────────────────────────────
_PMEMO: dict[str, pd.Series | None] = {}


def _prem_close(sym: str) -> pd.Series | None:
    if sym not in _PMEMO:
        p = perp_of(sym.removesuffix(".P"))
        f = fetch.OUT / f"{p}.parquet"
        d = _cut(pd.read_parquet(f)) if p and f.exists() else None
        if d is not None:
            d = d[d["p_high"] > d["p_low"]]  # a flat hour had no samples (halted or delisted perp): not a reading
        _PMEMO[sym] = None if d is None or d.empty else d["p_close"].astype(float)
    return _PMEMO[sym]


def basis_series(df: pd.DataFrame, n: float) -> pd.Series:
    if len(df) < 2:
        return pd.Series(np.nan, index=df.index)
    sym = str(df.attrs.get("symbol") or "").upper().partition(":")[2]
    prem = _prem_close(sym) if sym else None
    if prem is None or prem.empty:
        return pd.Series(np.nan, index=df.index)
    step = pd.Series(df.index).diff().median()
    close = df.index + step
    ct = (prem.index + pd.Timedelta("1h")).values
    cum = np.concatenate([[0.0], np.cumsum(prem.to_numpy())])
    hi = np.searchsorted(ct, close.values, side="right")
    lo = np.searchsorted(ct, (close - pd.Timedelta(days=n)).values, side="right")
    cnt = hi - lo
    with np.errstate(invalid="ignore", divide="ignore"):
        out = 100 * (cum[hi] - cum[lo]) / np.where(cnt > 0, cnt, np.nan)
    return pd.Series(out, index=df.index).where(close - pd.Timedelta(days=n) >= prem.index[0])


_orig_build = expr.build_functions


def _build_functions(df: pd.DataFrame):
    f = _orig_build(df)
    f["basis"] = lambda n=1: basis_series(df, float(n))
    return f


expr.build_functions = _build_functions


# ── checks (as crypto_round6/holdout.py) ───────────────────────────────────────────────────────────────────────
def control_spec(path: Path, mode: str) -> Path:
    """mode: "" = every coin-day inside the rule's BTC filter; "-nobtc" = without it; "-nobasis" = the rule without
    its basis(...) condition (the edge critic's control, fixed before the holdout look on 2026-12-05)."""
    d = yaml.safe_load(path.read_text())
    rules = d["short"]["rules"]
    btc = [r for r in rules if r.startswith("btc(")]
    d["short"]["rules"] = {"": ["close > 0", "basis(1) > -100"] + btc, "-nobtc": ["close > 0", "basis(1) > -100"],
                           "-nobasis": [r for r in rules if not r.startswith("basis(")]}[mode]
    d["short"].pop("confluences", None)
    d["long"] = None
    p = OUT / "basis" / "holdout" / f"{path.stem}-control{mode}.yaml"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(yaml.safe_dump(d, sort_keys=False))
    return p


def by_day_t(t: pd.DataFrame) -> float:
    m = t.groupby(t["entry_time"].dt.normalize())["r"].mean()
    return float(m.mean() / (m.std(ddof=1) / np.sqrt(len(m)))) if len(m) > 2 and m.std(ddof=1) > 0 else float("nan")


def without_best(t: pd.DataFrame, key: pd.Series, k: int = 3) -> float:
    s = t.groupby(key)["r"].sum().sort_values(ascending=False)
    rest = t[~key.isin(s.index[:k])]
    return float(rest["r"].mean()) if len(rest) else float("nan")


def random_checks(sig: pd.DataFrame, base: pd.DataFrame, n: int = 200, seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    base = base.assign(day=base["entry_time"].dt.normalize())
    coin = {c: g["r"].to_numpy() for c, g in base.groupby("symbol")}
    day = {d: g for d, g in base.groupby("day")}
    days = sig["entry_time"].dt.normalize()
    pools = [(day[d][day[d]["symbol"] != c]["r"].to_numpy() if d in day else np.array([]))
             for c, d in zip(sig["symbol"], days, strict=True)]
    cover = sum(len(p) > 0 for p in pools)
    anyd, same = [], []
    for _ in range(n):
        anyd.append(np.mean([rng.choice(coin[c]) for c in sig["symbol"] if c in coin]))
        same.append(np.mean([rng.choice(p) for p in pools if len(p)]))
    a = float(sig["r"].mean())
    return {"actual": round(a, 3),
            "any_day": {"mean": round(float(np.mean(anyd)), 3), "beats": round(float(np.mean(np.array(anyd) < a)), 3)},
            "same_day": {"mean": round(float(np.mean(same)), 3), "beats": round(float(np.mean(np.array(same) < a)), 3),
                         "covered": f"{cover}/{len(sig)}"}}


def _coin(a):
    return r2.run_coin(a)


def trades(spec: Path, coins: list[str], workers: int) -> pd.DataFrame:
    with mp.get_context("fork").Pool(workers) as pool:   # fork: workers keep this file's loader and basis hook
        parts = pool.map(_coin, [(str(spec), "swing", s, DATA_START, f"{CUT:%Y-%m-%d}") for s in coins], chunksize=2)
    t = pd.concat([p for p in parts if len(p)], ignore_index=True)
    assert t["entry_time"].max() < CUT and t["exit_time"].max() < CUT
    return t


def main() -> None:
    global CUT
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--top", type=int, default=250)
    ap.add_argument("--start", default=f"{HOLDOUT0:%Y-%m-%d}")
    ap.add_argument("--end", default=f"{pit.END - pd.Timedelta('1D'):%Y-%m-%d}", help="last entry day (inclusive)")
    ap.add_argument("--window-check", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    path = Path(a.spec).resolve()
    w0, CUT = pd.Timestamp(a.start, tz="UTC"), pd.Timestamp(a.end, tz="UTC") + pd.Timedelta("1D")
    assert CUT <= pit.END
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    if a.window_check:
        if CUT > HOLDOUT0:
            sys.exit("refused: a --window-check window must end before 2024-07-01")
    else:
        looks = json.loads(LOOKS.read_text()) if LOOKS.exists() else {}
        if sha in looks:
            sys.exit(f"refused: {path.name} ({sha[:12]}) already had its look on {looks[sha]['at']}")
        looks[sha] = {"file": str(path.relative_to(ROOT)), "top": a.top, "start": a.start, "end": a.end,
                      "at": pd.Timestamp.now(tz="UTC").isoformat()}
        LOOKS.parent.mkdir(parents=True, exist_ok=True)
        LOOKS.write_text(json.dumps(looks, indent=1))       # logged before any number is computed
        if CUT > HOLDOUT0:                                    # premium months not cached yet (2024-07 on)
            fetch.OUT.mkdir(parents=True, exist_ok=True)
            listed = sorted(p.rstrip("/").rsplit("/", 1)[-1] for p in pit._list(fetch.PREFIX, True))
            coins_p = set(json.loads((pit.CACHE / "perp_coin_symbols.json").read_text()))
            end_m = f"{CUT:%Y-%m}" if CUT.day == 1 else f"{CUT + pd.offsets.MonthBegin(1):%Y-%m}"
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(8) as ex:
                list(ex.map(lambda s: fetch.fetch_symbol(s, end_m), [s for s in listed if s in coins_p]))

    t0 = time.time()
    members = {m: v for m, v in pit.pit_members(top_n=a.top).items() if pd.Timestamp(m + "-01", tz="UTC") < CUT}
    coins = sorted({s for v in members.values() for s in v})
    t = trades(path, coins, a.workers)
    t = t[r2.member_mask(t, members)]
    hold = t[(t["entry_time"] >= w0) & (t["entry_time"] < CUT)]
    ref = t[t["entry_time"] < w0]
    span = (CUT - w0).days / 365.25
    res = r2.evaluate(hold, ref, "swing", span)
    h1 = hold[~hold["x2"]].copy()
    wcoins = sorted({s for m, v in members.items() if m >= f"{w0:%Y-%m}" for s in v})
    rnd = {}
    for mode in ("", "-nobtc", "-nobasis"):
        base = trades(control_spec(path, mode), wcoins, a.workers)
        base = base[r2.member_mask(base, members) & ~base["x2"] & (base["entry_time"] >= w0) & (base["entry_time"] < CUT)]
        rnd[mode] = random_checks(h1, base) if len(h1) else None
    res.update({
        "file": str(path.relative_to(ROOT)), "sha256": sha, "top": a.top, "window": [a.start, a.end],
        "window_check": a.window_check, "entry_days": int(h1["entry_time"].dt.normalize().nunique()),
        "t_by_entry_day": round(by_day_t(h1), 2),
        "without_best3_coins": round(without_best(h1, h1["symbol"]), 3),
        "without_best3_months": round(without_best(h1, h1["entry_time"].dt.strftime("%Y-%m")), 3),
        "random": rnd[""], "any_day_unfiltered": rnd["-nobtc"]["any_day"] if rnd["-nobtc"] else None,
        "same_day_without_basis": rnd["-nobasis"]["same_day"] if rnd["-nobasis"] else None,
        "seconds": round(time.time() - t0),
    })
    out = OUT / "basis" / "holdout" / f"{path.stem}{'-window-' + a.start + '-' + a.end if a.window_check else ''}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1, default=str))
    hold.to_csv(out.with_suffix(".trades.csv"), index=False)   # 1x and 2x rows, for the funding count after the look
    print(json.dumps({k: v for k, v in res.items() if k != "years"}, default=str))
    print("years:", json.dumps(res.get("years"), default=str))


if __name__ == "__main__":
    main()
