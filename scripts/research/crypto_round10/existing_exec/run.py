"""Design runs (entries before 2024-07-01): every parent and pre-declared version on the same coins, bars and costs,
with real funding, the every-day control pools and, for stop-order entries, every order placed (unfilled = 0R).

  .venv/bin/python scripts/research/crypto_round10/existing_exec/run.py LDS DON CR SQZ ICT [--workers 2]

Writes data/results/research/crypto_round10/existing_exec/trades-<GROUP>.parquet and placements-<GROUP>.parquet.
"""

from __future__ import annotations

import argparse
import functools
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402  (first: cut loaders and hooks)
import versions as V  # noqa: E402

from edgewise.backtest import batch, engine  # noqa: E402
from edgewise.strategies import spec as specmod  # noqa: E402
from edgewise.strategies.spec import load_spec, trade_kind  # noqa: E402

_REAL_BUILD = specmod.build_signals
_ORIG_CONF = engine._confirm_arrays
_LTF: dict[int, pd.DataFrame] = {}


@functools.lru_cache(maxsize=8)
def _conf_cached(cf_text: str, ltf_id: int, short: bool):
    return _ORIG_CONF(yaml.safe_load(cf_text), _LTF[ltf_id], short)


def _conf_key(cf, ltf, short):
    """engine._confirm_arrays, memoised per coin (the 1h trigger is the same for every run of one coin)."""
    _LTF[id(ltf)] = ltf
    return _conf_cached(yaml.safe_dump(cf, sort_keys=True), id(ltf), short)


engine._confirm_arrays = _conf_key


def jobs(group: str) -> list[tuple[str, Path, tuple | None]]:
    parent = V.STRAT / f"{V.PARENTS[group][0]}.yaml"
    out = [("parent", parent, None)]
    for vid, (key, _g, _t, _c, lvl) in V.VERSIONS.items():
        if key == group:
            out.append((vid, V.SPECS / f"{vid}.yaml", lvl))
    return out


def everyday(raw: dict, side: str) -> dict:
    """Same file with this side's entry rules replaced by `close > 0` and no confluences, the other side removed."""
    d = yaml.safe_load(yaml.safe_dump(raw))
    d[side] = {"rules": ["close > 0"]}
    d["short" if side == "long" else "long"] = None
    return d


def spec_from(raw: dict, path_hint: Path):
    tmp = lib.OUT / "tmp_specs"
    tmp.mkdir(exist_ok=True)
    p = tmp / f"{path_hint.stem}-{abs(hash(yaml.safe_dump(raw))) % 10**10}.yaml"
    if not p.exists():
        p.write_text(yaml.safe_dump(raw, sort_keys=False))
    return load_spec(str(p))


def mask(sig: pd.DataFrame, months: set[str] | None) -> pd.DataFrame:
    ok = sig.index < lib.CUT
    if months is not None:
        ok &= sig.index.strftime("%Y-%m").isin(months)
    for k in ("long_entry", "short_entry"):
        sig[k] = sig[k].astype(bool) & ok
    return sig


def run_engine(s, seg, name, sig, cst, ltf):
    engine.build_signals = lambda _s, _d, g=sig: g
    try:
        return engine.run(s, seg, name, costs=cst, ltf=ltf)
    finally:
        engine.build_signals = _REAL_BUILD


def run_level(s, seg, name, sig, cst, ltf, col: str) -> pd.DataFrame:
    """G3 rule with the level of the signal bar that opened the trade (long only here): exit at the next open after a
    close below it. One trade at a time: entries allowed from `start`; the exit rule uses the opening signal's level;
    if the trade came from another signal (an earlier one expired), run again with that signal's level."""
    le0 = sig["long_entry"].to_numpy(bool).copy()
    base_exit = np.asarray(sig["exit_long"], bool)
    lvl, close = sig[col].to_numpy(float), seg["close"].to_numpy(float)
    idx, n, start, rows = seg.index, len(seg), 0, []
    assert (s.exit.get("target") or {}).get("type") == "none" and not (s.exit.get("manage") or {}).get("trail")
    hard = s.exit.get("time_stop_bars")
    span = int(hard) + 8 if hard else None
    while start < n:
        le = le0.copy()
        le[:start] = False
        cand = np.flatnonzero(le)
        if not len(cand):
            break
        s0 = int(cand[0])
        first = None
        for _ in range(4):
            ex = base_exit | ((np.arange(n) > s0) & (close < lvl[s0]))
            sg = sig.copy()
            sg["long_entry"], sg["exit_long"] = le, ex
            # speed: run from the signal bar over the longest possible hold only (hard time stop + entry wait); the
            # rules here read no ATR or target that a shorter frame would change (targets none, no trail: asserted)
            b = s0 + span if span else n
            t = run_engine(s, seg.iloc[s0:b], name, sg.iloc[s0:b], cst, ltf).trades
            if len(t) and b < n and t.iloc[0]["reason"] == "end_of_data":
                raise AssertionError(f"hold longer than the window {name} {s0}")
            if t.empty:
                break
            first = t.iloc[0]
            e = int(idx.get_indexer([first["entry_time"]])[0])
            s_open = int(cand[cand < e][-1])
            if s_open == s0:
                break
            s0, first = s_open, None
        if first is None:
            break
        first = first.copy()
        first["level"] = lvl[s0]
        rows.append(first)
        if first["reason"] == "end_of_data":
            break
        start = int(idx.get_indexer([first["exit_time"]])[0])
    return pd.DataFrame(rows).reset_index(drop=True)


def replay_stop(sig, seg, trades: pd.DataFrame, wb: int) -> list[dict]:
    """Every stop order the engine placed (engine.run step 1 + entry.stop block), filled or not."""
    le, se = sig["long_entry"].to_numpy(bool), sig["short_entry"].to_numpy(bool)
    sd, sds = sig["stop_dist"].to_numpy(float), sig["stop_dist_short"].to_numpy(float)
    idx = seg.index
    ent = {int(idx.get_indexer([x])[0]): k for k, x in enumerate(trades["entry_time"])} if len(trades) else {}
    spans = [(int(idx.get_indexer([a])[0]), int(idx.get_indexer([b])[0]))
             for a, b in zip(trades.get("entry_time", []), trades.get("exit_time", []))]
    busy = np.zeros(len(seg) + 1, bool)
    for a, b in spans:
        busy[a + 1:b + 1] = True   # a position open at step 1 of these bars
    out, pend = [], None
    for i in range(1, len(seg)):
        if pend is None and not busy[i]:
            d = 1 if le[i - 1] else (-1 if se[i - 1] else 0)
            dist = sd[i - 1] if d == 1 else sds[i - 1]
            if d and np.isfinite(dist) and dist > 0:
                pend = {"place": i, "until": i + wb, "dir": d}
        if pend is not None:
            if i in ent:
                out.append({"time": idx[pend["place"]], "side": "long" if pend["dir"] == 1 else "short",
                            "filled": True, "trade": ent[i]})
                pend = None
            elif i + 1 >= pend["until"]:
                out.append({"time": idx[pend["place"]], "side": "long" if pend["dir"] == 1 else "short",
                            "filled": False, "trade": -1})
                pend = None
    if pend is not None:  # still working when the data ends (placed in the last bars before the cut): unfilled
        out.append({"time": idx[pend["place"]], "side": "long" if pend["dir"] == 1 else "short",
                    "filled": False, "trade": -1})
    return out


def run_coin(args) -> tuple[pd.DataFrame, pd.DataFrame]:
    group, sym, months = args
    name = f"BINANCE:{sym}.P"
    cst = lib.costs(name)
    min_seg = 8 if group == "LDS" else 50
    _LTF.clear()
    _conf_cached.cache_clear()
    frames: dict[str, pd.DataFrame | None] = {}
    out, plc = [], []
    for job, path, lvl in jobs(group):
        raw = yaml.safe_load(path.read_text())
        spec = load_spec(str(path))
        tf = str(spec.timeframe)
        if tf not in frames:
            frames[tf] = lib.bars(sym, tf)
        df = frames[tf]
        if df is None:
            continue
        mode = trade_kind(spec.raw, tf)
        cf = (spec.raw.get("entry") or {}).get("confirm")
        stp = (spec.raw.get("entry") or {}).get("stop")
        ltf = None
        if cf:
            if "ltf" not in frames:
                frames["ltf"] = lib.bars(sym, "1h").copy()
                frames["ltf"].attrs["symbol"] = name
            ltf = frames["ltf"]
        sides = [x for x in ("long", "short") if raw.get(x)]
        runs = [("main", spec, None)] + [(f"ctrl_{sd}", spec_from(everyday(raw, sd), path), sd) for sd in sides]
        for k, seg in enumerate(lib.segments(df, tf, min_seg)):
            seg = seg.copy()
            seg.attrs["symbol"] = name
            per_day = 1 if tf == "1d" else batch.bars_per_day(seg, "UTC")
            cap, soft = ((int(batch.MODES[mode][x]) * per_day if batch.MODES[mode][x] else None)
                         for x in ("cap_days", "soft_days"))
            for kind, sp, _side in runs:
                s = batch.stock_spec(sp, mode, name, cap, None, soft)
                sig = mask(_REAL_BUILD(s, seg), months)
                if not (sig["long_entry"].any() or sig["short_entry"].any()):
                    continue
                for x2 in ((False, True) if kind == "main" else (False,)):
                    c = cst.scaled(2.0) if x2 else cst
                    if lvl:
                        t = run_level(s, seg, name, sig, c, ltf, lvl[0])
                    else:
                        res = run_engine(s, seg, name, sig, c, ltf)
                        t = res.trades
                        if stp and kind == "main":
                            pl = replay_stop(sig, seg, t, int(stp["within_bars"]))
                            m = res.meta["stop"]
                            assert len(pl) == m["placed"] and sum(p["filled"] for p in pl) == m["filled"], (sym, job, m)
                            if pl:
                                p = pd.DataFrame(pl)
                                p["R_trade"] = [t.iloc[j]["r"] if j >= 0 else 0.0 for j in p["trade"]]
                                p["entry_time"] = [t.iloc[j]["entry_time"] if j >= 0 else pd.NaT for j in p["trade"]]
                                p["job"], p["symbol"], p["seg"], p["x2"] = job, sym, k, x2
                                plc.append(p)
                    if t.empty:
                        continue
                    t = t.copy()
                    man = s.exit.get("manage") or {}
                    t["fund_r"] = lib.funding_r(t, sym, seg, man.get("partials") or [])
                    t["job"], t["kind"], t["symbol"], t["seg"], t["x2"], t["tf"] = job, kind, sym, k, x2, tf
                    keep = [c for c in ("entry_time", "exit_time", "side", "entry", "exit", "stop", "target", "r",
                                        "fund_r", "bars", "reason", "partials", "mfe_r", "mae_r", "job", "kind",
                                        "symbol", "seg", "x2", "tf", "level") if c in t]
                    if kind != "main":  # control pools: only what random_checks reads
                        keep = ["entry_time", "side", "r", "fund_r", "job", "kind", "symbol", "x2"]
                    out.append(t[keep])
    tr = pd.concat(out, ignore_index=True) if out else pd.DataFrame()
    for c in ("side", "reason", "job", "kind", "symbol", "tf"):
        if c in tr:
            tr[c] = tr[c].astype("category")
    pl = pd.concat(plc, ignore_index=True) if plc else pd.DataFrame()
    return tr, pl


def universe(group: str) -> list[tuple[str, str, set[str] | None]]:
    if V.PARENTS[group][1] == "all":
        return [(group, s, None) for s in lib.all_perps_before_cut()]
    mem = lib.members(100)
    months: dict[str, set[str]] = {}
    for m, coins in mem.items():
        for c in coins:
            months.setdefault(c, set()).add(m)
    return [(group, s, months[s]) for s in sorted(months)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("groups", nargs="+")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    for g in a.groups:
        t0 = time.time()
        u = universe(g)[: a.limit]
        trs, pls, parts, n_rows = [], [], [], 0
        tag = f"-limit{a.limit}" if a.limit else ""

        def flush() -> None:  # memory: write every ~40 coins to a part file, join them with pyarrow at the end
            nonlocal trs
            if trs:
                x = pd.concat(trs, ignore_index=True)
                for c in ("side", "reason", "job", "kind", "symbol", "tf"):
                    if c in x:
                        x[c] = x[c].astype(str)
                p = lib.OUT / f"part-{g}{tag}-{len(parts)}.parquet"
                x.to_parquet(p)
                parts.append(p)
                trs = []

        with ProcessPoolExecutor(a.workers) as ex:
            for k, (tr, pl) in enumerate(ex.map(run_coin, u, chunksize=4), 1):
                if len(tr):
                    trs.append(tr)
                    n_rows += len(tr)
                if len(pl):
                    pls.append(pl)
                if k % 40 == 0:
                    flush()
        flush()
        import pyarrow as pa
        import pyarrow.parquet as pq
        tabs = [pq.read_table(p) for p in parts]
        tab = pa.concat_tables(tabs, promote_options="default")  # a part without a column gets nulls
        assert pd.Timestamp(pa.compute.max(tab["entry_time"]).as_py()) < lib.CUT
        pq.write_table(tab, lib.OUT / f"trades-{g}{tag}.parquet")
        for p in parts:
            p.unlink()
        if pls:
            pd.concat(pls, ignore_index=True).to_parquet(lib.OUT / f"placements-{g}{tag}.parquet")
        print(f"{g}: {len(u)} coins, {n_rows} trade rows, {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
