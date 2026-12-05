"""Exit maps and entry features for the fast search path.

Exit map (one per exit configuration, space.exit_cfg): for every coin-day that could be a signal day (point-in-time
top-100 member in the entry month, finite ATR stop, and the regime true when the version exits on the regime), the R
and the exit bar of ONE trade entered at the next open, run by the repo engine on the bars from that day on
(`engine.build_signals` patched to the version's own signal frame with only that entry, `engine.atr_fn` to the
whole-listing ATR). Entries are then sequenced one position per coin (fast.py), member months only.

Features: every space.py condition, confluence and regime, evaluated with the repo Evaluator on each listing.
"""

from __future__ import annotations

import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import common as C  # noqa: E402
import custom  # noqa: E402,F401
import search as S  # noqa: E402
import space as P  # noqa: E402
from edgewise.backtest import batch, engine  # noqa: E402
from edgewise.strategies.expr import Evaluator  # noqa: E402
from edgewise.strategies.spec import build_signals, load_spec  # noqa: E402

MAPS, FEATS = C.OUT / "maps", C.OUT / "features"
MAPS.mkdir(exist_ok=True)
FEATS.mkdir(exist_ok=True)
SIGCOLS = ["long_entry", "short_entry", "exit_long", "exit_short", "early_long", "early_short", "stop_dist",
           "stop_dist_short", "long_score", "short_score"]
_orig_bs, _orig_atr = engine.build_signals, engine.atr_fn
_CTX: dict = {}


def _bs(spec, df):
    i0, n = _CTX["i0"], len(df)
    sig = _CTX["sig"].iloc[i0:i0 + n].copy()
    sig.iloc[0, sig.columns.get_loc("long_entry" if _CTX["dir"] == 1 else "short_entry")] = True
    return sig


def _atr(df, n=14):
    key = int(n)
    if key not in _CTX["atr"]:
        _CTX["atr"][key] = _orig_atr(_CTX["seg"], key)
    return _CTX["atr"][key].iloc[_CTX["i0"]:_CTX["i0"] + len(df)]


class Coin:
    def __init__(self, x: dict, sym: str):
        v = P.full({**x, "conds": ["don20"]} if x["mkt"] != "-" else {**x, "mkt": "none", "conds": ["don20"]})
        self.x, self.dir, self.sym = x, (1 if x["side"] == "L" else -1), sym
        spec = load_spec(S.write_spec(v))
        self.segs = []
        for seg in S.coin_segments(sym):
            s = batch.stock_spec(spec, "swing", f"BINANCE:{sym}", S.CAP_DAYS, None, int(batch.MODES["swing"]["soft_days"]))
            full = build_signals(s, seg)
            sig = full[SIGCOLS].copy()
            sig["long_entry"], sig["short_entry"] = False, False
            sd = sig["stop_dist" if self.dir == 1 else "stop_dist_short"].to_numpy(float)
            self.segs.append({"seg": seg, "s": s, "sig": sig, "sd": sd, "costs": engine.Costs.from_spec(s), "atr": {}})

    def sim(self, k: int, i: int, cost_mult: float = 1.0) -> tuple[float, int]:
        g = self.segs[k]
        n = int(self.x["cap"] or S.CAP_DAYS) + 3
        sl = g["seg"].iloc[i:i + n + 1]
        _CTX.update(sig=g["sig"], dir=self.dir, seg=g["seg"], atr=g["atr"], i0=i)
        engine.build_signals, engine.atr_fn = _bs, _atr
        try:
            costs = g["costs"] if cost_mult == 1 else g["costs"].scaled(cost_mult)
            t = engine.run(g["s"], sl, f"BINANCE:{self.sym}", costs=costs).trades
        finally:
            engine.build_signals, engine.atr_fn = _orig_bs, _orig_atr
        if t.empty:
            return np.nan, -1
        return float(t["r"].iloc[0]), int(g["seg"].index.get_loc(t["exit_time"].iloc[0]))


def _regime(seg: pd.DataFrame, mkt: str, side: str) -> np.ndarray:
    ev = Evaluator(seg)
    m = pd.Series(True, index=seg.index)
    for r in P.MKT[mkt][0 if side == "L" else 1]:
        m &= ev.eval_bool(r)
    return m.to_numpy(bool)


def _map_coin(a: tuple) -> pd.DataFrame:
    x, sym, mem_months, only = a  # only: {k: set of bar indexes} to compute, or None for every eligible day
    c = Coin(x, sym)
    rows = []
    for k, g in enumerate(c.segs):
        if only is not None and k not in only:
            continue
        idx = g["seg"].index
        reg = _regime(g["seg"], x["mkt"], x["side"]) if x["rx"] and x["mkt"] not in ("-", "none") else None
        months = idx.strftime("%Y-%m")
        for i in range(len(idx) - 1):
            if months[i + 1] not in mem_months or not (np.isfinite(g["sd"][i]) and g["sd"][i] > 0):
                continue
            if reg is not None and not reg[i]:
                continue
            if only is not None and i not in only[k]:
                continue
            r, xi = c.sim(k, i)
            rows.append((sym, k, i, r, xi))
    return pd.DataFrame(rows, columns=["sym", "k", "i", "r", "xi"])


def build_map(x: dict, workers: int = 3, need: pd.DataFrame | None = None) -> pd.DataFrame:
    """The whole map (every eligible top-100 member day), or with `need` (sym, k, i rows) only the rows still missing
    from the stored map. Rows not in the map read as no entry (NaN) in fast.py, so callers ask for every row they use."""
    f = MAPS / f"{P.xid(x)}.parquet"
    old = pd.read_parquet(f) if f.exists() else None
    if old is not None and need is None:
        return old
    m100 = C.members(100)
    syms = C.ever(m100)
    mem_of = {s: {m for m, v in m100.items() if s in v} for s in syms}
    only: dict[str, dict[int, set[int]]] | None = None
    if need is not None:
        if old is not None:
            need = need.merge(old[["sym", "k", "i"]], on=["sym", "k", "i"], how="left", indicator=True)
            need = need[need["_merge"] == "left_only"]
        if need.empty:
            return old
        only = {}
        for (s, k), g in need.groupby(["sym", "k"]):
            only.setdefault(s, {})[int(k)] = set(g["i"].astype(int))
        syms = [s for s in syms if s in only]
    t0 = time.time()
    with ProcessPoolExecutor(workers) as ex:
        parts = list(ex.map(_map_coin, [(x, s, mem_of[s], None if only is None else only[s]) for s in syms],
                            chunksize=1 if only is not None else 4))
    new = pd.concat(parts, ignore_index=True)
    out = new if old is None else pd.concat([old, new], ignore_index=True)
    out.to_parquet(f)
    C.log({"xid": P.xid(x), "x": x, "rows": len(out), "added": len(new), "partial": need is not None or None,
           "sec": round(time.time() - t0)}, "maps.jsonl")
    print(f"map {P.xid(x)} {x}: {len(out)} entries, {time.time() - t0:.0f}s", flush=True)
    return out


# ── features ───────────────────────────────────────────────────────────────────────────────────────────────
def feature_exprs() -> dict[str, str]:
    e = {f"L:{k}": v for k, v in P.COND_L.items()} | {f"S:{k}": v for k, v in P.COND_S.items()}
    e |= {f"CL{j}": w for j, (_, w) in enumerate(P.CONF_L)} | {f"CS{j}": w for j, (_, w) in enumerate(P.CONF_S)}
    for key, (lo, sh) in P.MKT.items():
        if lo:
            e[f"ML:{key}"] = " and ".join(f"({r})" for r in lo)
            e[f"MS:{key}"] = " and ".join(f"({r})" for r in sh)
    return e


def _feat_coin(sym: str, names: list[str] | None = None) -> pd.DataFrame:
    exprs = feature_exprs()
    if names is not None:
        exprs = {k: exprs[k] for k in names}
    parts = []
    for k, seg in enumerate(S.coin_segments(sym)):
        ev = Evaluator(seg)
        d = {"sym": sym, "k": k, "i": np.arange(len(seg)), "t": seg.index}
        for name, ex in exprs.items():
            d[name] = ev.eval_bool(ex).to_numpy(bool)
        parts.append(pd.DataFrame(d))
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def build_features(workers: int = 3) -> pd.DataFrame:
    f = FEATS / "all.parquet"
    if f.exists():
        return pd.read_parquet(f)
    syms = C.ever(C.members(100))
    t0 = time.time()
    with ProcessPoolExecutor(workers) as ex:
        parts = [p for p in ex.map(_feat_coin, syms, chunksize=2) if not p.empty]
    out = pd.concat(parts, ignore_index=True)
    assert out["t"].max() < C.HOLD
    out.to_parquet(f)
    print(f"features: {len(out)} rows x {out.shape[1]} cols, {time.time() - t0:.0f}s", flush=True)
    return out


def _feat_extra(a: tuple) -> pd.DataFrame:
    return _feat_coin(*a)


def build_extra(workers: int = 3) -> pd.DataFrame | None:
    """Feature columns added to space.py after all.parquet was built (same rows, merged on sym, k, i)."""
    f = FEATS / "extra.parquet"
    have = set(pd.read_parquet(FEATS / "all.parquet", columns=None).columns) if False else set(
        __import__("pyarrow.parquet", fromlist=["x"]).ParquetFile(FEATS / "all.parquet").schema.names)
    old = pd.read_parquet(f) if f.exists() else None
    if old is not None:
        have |= set(old.columns)
    names = [k for k in feature_exprs() if k not in have]
    if not names:
        return old
    syms = C.ever(C.members(100))
    with ProcessPoolExecutor(workers) as ex:
        parts = [p for p in ex.map(_feat_extra, [(s, names) for s in syms], chunksize=2) if not p.empty]
    new = pd.concat(parts, ignore_index=True)
    assert new["t"].max() < C.HOLD
    new = new.drop(columns=["t"])
    out = new if old is None else old.merge(new, on=["sym", "k", "i"], how="outer")
    out.to_parquet(f)
    print(f"extra features: {names}", flush=True)
    return out


if __name__ == "__main__":
    build_features()
    build_map(P.exit_cfg({}))
