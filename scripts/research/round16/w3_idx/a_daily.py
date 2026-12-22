"""Part A, daily: the 8 daily rules' fired entries, near-misses (all, and the live path's pick), and random entries,
through the official engine on every panel stock (PREREG.md, Part A).

  .venv/bin/python scripts/research/round16/w3_idx/a_daily.py [--workers 4] [--limit N]
Writes out/a_daily_trades.parquet, out/a_daily_errors.txt.
"""
from __future__ import annotations

import argparse
import time
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import w3common as K

C, w, batch = K.C, K.w, K.batch
CAP, SOFT = 126, 105
P_RANDOM = 0.03
KEEP = ["entry_time", "exit_time", "entry", "exit", "stop", "qty", "pnl", "r", "bars", "reason"]


def _init() -> None:
    K.prime()


def frame(sym: str, d: pd.DataFrame) -> pd.DataFrame:
    df = d[["open", "high", "low", "close", "volume"]].copy()
    df.index = pd.DatetimeIndex(d.index).tz_localize("UTC")
    df.attrs["symbol"] = sym
    df.attrs["ppy"] = 242
    return df


def job(sym: str) -> tuple[list[dict], list[str]]:
    d = C.panel()[sym]
    df = frame(sym, d)
    if len(df) < batch.MIN_BARS:
        return [], []
    code = sym.split(":")[1]
    vol = df["volume"].to_numpy(float)
    traded = (vol > 0) & (pd.Series(vol).rolling(20, min_periods=1).max().to_numpy() > 0)
    val = (df["close"] * df["volume"]).rolling(20, min_periods=15).median().to_numpy()
    days_num = ((d.index - C.DAY0).days).to_numpy()
    o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    _, up_locked, _, full_dn, _ = C.lock_flags(days_num, o, h, l, c)
    rng = np.random.default_rng(zlib.crc32(sym.encode()) ^ 16)
    tabs, runs = {}, {}
    for stem in K.DAILY:
        sp = K.spec(stem)
        ss = batch.stock_spec(sp, "swing", sym, CAP, None, SOFT)
        sig = w.base_signals(ss, df)
        tabs[stem] = K.bar_table(stem, ss, sig, traded)
        runs[stem] = (ss, sig)
    # the live path's pick per bar: no NM on a bar where any rule fired; else the first row by grade, share, order
    n = len(df)
    any_fired = np.zeros(n, bool)
    for t in tabs.values():
        any_fired |= t["fired"]
    best = np.full(n, -1)
    best_key = np.full(n, np.inf)
    for si, stem in enumerate(K.DAILY):
        t = tabs[stem]
        key = K.GRADE[stem] * 10 - t["share"] + si * 1e-3
        better = t["nm"] & ~any_fired & (key < best_key)
        best[better], best_key[better] = si, key[better]
    out, errs = [], []
    for si, stem in enumerate(K.DAILY):
        ss, sig = runs[stem]
        t = tabs[stem]
        mk = K.market_spec(ss)
        wbars = int(((ss.raw.get("entry") or {}).get("stop") or {}).get("within_bars") or 0)
        rnd = traded & t["valid"] & (rng.random(n) < P_RANDOM)
        plan = [("F", ss, t["fired"], (1.0, 2.0)), ("NM", mk, t["nm"], (1.0, 2.0)),
                ("LIVE", mk, best == si, (1.0, 2.0)), ("RND", mk, rnd, (1.0,))]
        for kind, s_run, mask, ks in plan:
            if not mask.any():
                continue
            for k in ks:
                try:
                    tr = w.run_gated(s_run, df, code, sig, None, cost_k=k, forced=mask)
                except Exception as e:  # noqa: BLE001 - reported
                    errs.append(f"{sym} {stem} {kind} k{k}: {type(e).__name__}: {str(e)[:80]}")
                    continue
                if tr.empty:
                    continue
                tr = tr[KEEP].copy()
                tr = K.fix_locked_exits(tr, df, full_dn, s_run, k)
                gi = df.index.get_indexer(tr["entry_time"])
                for row, j in zip(tr.itertuples(index=False), gi, strict=True):
                    if kind == "F" and wbars:
                        cand = [q for q in range(max(j - wbars, 0), j) if mask[q]]
                    else:
                        cand = [j - 1] if j > 0 and mask[j - 1] else []
                    if not cand:
                        errs.append(f"{sym} {stem} {kind}: no signal bar before {row.entry_time}")
                        continue
                    q = cand[-1] if kind == "F" else cand[0]
                    miss = [nm for nm, m in zip(t["names"], t["miss_mask"][q], strict=True) if m]
                    out.append({"strat": stem, "kind": kind, "k": k, "sym": sym, "sig_day": d.index[q],
                                "entry_day": d.index[j], "exit_day": row.exit_time.tz_localize(None).normalize(),
                                "r": float(row.r), "pct": 100 * float(row.pnl) / abs(float(row.entry) * float(row.qty)),
                                "bars": int(row.bars), "reason": str(row.reason), "share": float(t["share"][q]),
                                "mg": bool(t["mg"][q]), "mt": bool(t["mt"][q]), "mc": int(t["mc"][q]),
                                "gate_only": bool(t["gate_only"][q]), "missing": " | ".join(miss),
                                "value20": float(val[q]) if np.isfinite(val[q]) else np.nan,
                                "entry_up_locked": bool(up_locked[j]), "exit_locked": bool(row.exit_locked),
                                "stop_pct": 100 * (float(row.entry) - float(row.stop)) / float(row.entry)})
    return out, errs


def main(workers: int, limit: int | None) -> None:
    K.OUT.mkdir(exist_ok=True)
    syms = sorted(C.panel())[: limit or None]
    t0 = time.time()
    rows, errs = [], []
    with ProcessPoolExecutor(workers, initializer=_init) as ex:
        for i, (r, e) in enumerate(ex.map(job, syms, chunksize=4)):
            rows += r
            errs += e
            if i % 100 == 0:
                print(f"{i}/{len(syms)} {time.time() - t0:.0f}s", flush=True)
    df = pd.DataFrame(rows)
    name = "a_daily_trades.parquet" if not limit else "a_daily_test.parquet"
    df.to_parquet(K.OUT / name, index=False)
    (K.OUT / "a_daily_errors.txt").write_text("\n".join(errs), encoding="utf-8")
    print(f"{len(df)} rows, {len(errs)} errors, {time.time() - t0:.0f}s")
    print(df.groupby(["kind", "k"]).size().to_string() if len(df) else "")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    main(a.workers, a.limit)
