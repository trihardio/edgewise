"""Round 14.5 A task 5: N1 recovery leaders (specs/n1-*.yaml) through the official engine, every stock, 1x and 2x,
with the two controls of PREREG.md (W1 rsl.py method, copied: the control spec = the version's spec with its long rules
cut to the two regime clauses, plus the universe rules; its long_entry masked to the drawn bars), and the paper-route
pass rule.

  .venv/bin/python scripts/research/round14_5/a_idx/newrule.py [--draws 5] [--workers 8]
Writes out/n1_trades.parquet, out/n1.json, out/n1.md.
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
import run_engine as RE  # noqa: E402

C, RT = RE.C, RE.RT
OUT = HERE / "out"
VERSIONS = ["n1-40", "n1-80"]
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
    return dataclasses.replace(s, long=dataclasses.replace(s.long, rules=list(s.long.rules[:2])))


def _rules():
    from edgewise.backtest import pumps
    return [*pumps.filter_rules("idx", 1), RT.FLOOR]


def job_rule(sym: str):
    MASK["m"] = None
    return RT.run_stock(sym, C.panel()[sym], VERSIONS, spec_override=spec)


def job_elig(a):
    stem, sym = a
    from edgewise.backtest import batch
    from edgewise.strategies.spec import build_signals
    d = C.panel()[sym]
    df = RT.stock_frame(sym, d)
    if len(df) < batch.MIN_BARS:
        return sym, np.array([], int)
    s = batch.stock_spec(control_spec(stem), RT.MODE, sym, RT.CAP, _rules(), RT.SOFT)
    MASK["m"] = None
    le = build_signals(s, df)["long_entry"].to_numpy(bool)
    return sym, ((d.index - C.DAY0).days).to_numpy()[le]


def job_masked(a):
    stem, sym, days, per = a
    from edgewise.backtest import batch, engine
    d = C.panel()[sym]
    df = RT.stock_frame(sym, d)
    dn = ((d.index - C.DAY0).days).to_numpy()
    MASK["m"] = np.isin(dn, np.asarray(days, int))
    s = batch.stock_spec(control_spec(stem), RT.MODE, sym, RT.CAP, _rules(), RT.SOFT)
    try:
        t = engine.run(s, df, sym).trades
    finally:
        MASK["m"] = None
    if t.empty:
        return []
    t = t[t["reason"] != "end_of_data"]
    return [(float(r), per) for r in t["r"]]


def episode_after(day: pd.Timestamp) -> str:
    ep = C.episodes()
    prev = ep[ep["last"] < day]
    return "before any" if prev.empty else f"after {prev.iloc[-1]['first'].date()}..{prev.iloc[-1]['last'].date()}"


def verdict(stem: str, tr: pd.DataFrame, ctrl: dict) -> dict:
    t = tr[(tr["strategy"] == stem) & (tr["reason"] != "end_of_data") & ~tr["entry_up_locked"]].copy()
    t["day_key"] = t["sig_day"]
    out = {}
    for per, m in (("design", t["sig_day"] < C.SPLIT), ("validation", t["sig_day"] >= C.SPLIT)):
        a, b = t[m & (t["k"] == 1.0)], t[m & (t["k"] == 2.0)]
        s = C.summary(a, None, b["r"])
        if per == "validation" and len(a):
            s["by_episode"] = {e: (len(x), round(float(x["r"].mean()), 3))
                               for e, x in a.groupby(a["sig_day"].map(episode_after))}
            s["by_year"] = {int(y): (len(x), round(float(x["r"].mean()), 3)) for y, x in a.groupby(a["sig_day"].dt.year)}
        s["ctrl_a"], s["ctrl_b"] = ctrl["a"][per], ctrl["b"][per]
        out[per] = s
    d, v = out["design"], out["validation"]
    big = lambda x: x is not None and np.isfinite(x)  # noqa: E731
    dz = [d.get("trades", 0) >= 30, d.get("days", 0) >= 20, d.get("mean_r", -1) > 0, d.get("boot_p5", -1) > 0,
          d.get("pf", 0) >= 1.2, d.get("mean_r_2x", -1) > 0,
          big(d["ctrl_a"]) and d.get("mean_r", -9) > d["ctrl_a"], big(d["ctrl_b"]) and d.get("mean_r", -9) > d["ctrl_b"]]
    eps = v.get("by_episode", {})
    pos = sum(1 for n, r in eps.values() if r > 0)
    vz = [v.get("trades", 0) >= 30, v.get("mean_r", -1) > 0, v.get("mean_r_2x", -1) > 0, v.get("pf", 0) >= 1.1,
          (v.get("wo_best5") or -1) > 0, big(v["ctrl_a"]) and v.get("mean_r", -9) > v["ctrl_a"], pos >= len(eps) / 2]
    out["design_checks"] = dict(zip(["n>=30", "days>=20", "mean>0", "p5>0", "pf>=1.2", "2x>0", "beats a", "beats b"],
                                    dz, strict=True))
    out["validation_checks"] = dict(zip(["n>=30", "mean>0", "2x>0", "pf>=1.1", "wo_best5>0", "beats a",
                                         "half episodes"], vz, strict=True))
    out["pass"] = bool(all(dz) and all(vz))
    return out


def main(draws: int, workers: int) -> None:
    t0 = time.time()
    syms = sorted(C.panel())
    with ProcessPoolExecutor(workers, initializer=_init) as ex:
        rows, errs = [], []
        for out, e in ex.map(job_rule, syms, chunksize=4):
            rows += out
            errs += e
        tr = pd.DataFrame(rows)
        for c in ("sig_day", "entry_day", "exit_day"):
            tr[c] = pd.to_datetime(tr[c]).astype("datetime64[ns]")
        tr["regime"] = tr["sig_day"].map(C.regimes()["regime"])
        tr.to_parquet(OUT / "n1_trades.parquet", index=False)
        print(f"rule trades {len(tr)}, errors {len(errs)}, {time.time() - t0:.0f}s", flush=True)
        rng = np.random.default_rng(145)
        res = {}
        for stem in VERSIONS:
            elig = dict(ex.map(job_elig, [(stem, s) for s in syms], chunksize=8))
            by_day: dict[int, list[str]] = {}
            for s, ds in elig.items():
                for x in ds:
                    by_day.setdefault(int(x), []).append(s)
            t = tr[(tr["strategy"] == stem) & (tr["k"] == 1.0) & (tr["reason"] != "end_of_data") & ~tr["entry_up_locked"]]
            sig_n = ((t["sig_day"] - C.DAY0).dt.days).to_numpy()
            ctl = {"a": {"design": [], "validation": []}, "b": {"design": [], "validation": []}}
            for _ in range(draws):
                ja = []
                for (sym, per), g in t.groupby([t["sym"], t["sig_day"] < C.SPLIT]):
                    pool = elig.get(sym, np.array([], int))
                    pool = pool[(pool < C.dnum(C.SPLIT)) == per]
                    if len(pool):
                        ja.append((stem, sym, sorted(rng.choice(pool, size=min(len(g), len(pool)), replace=False)),
                                   bool(per)))
                jb: dict[tuple[str, bool], list[int]] = {}
                for dn in sig_n:
                    signalled = set(t.loc[sig_n == dn, "sym"])
                    others = [s for s in by_day.get(int(dn), []) if s not in signalled]
                    if others:
                        jb.setdefault((str(rng.choice(others)), int(dn) < C.dnum(C.SPLIT)), []).append(int(dn))
                jbl = [(stem, s, ds, per) for (s, per), ds in jb.items()]
                for key, jobs in (("a", ja), ("b", jbl)):
                    rs = [x for lst in ex.map(job_masked, jobs, chunksize=4) for x in lst]
                    for per, flag in (("design", True), ("validation", False)):
                        v = [r for r, g in rs if g == flag]
                        ctl[key][per].append(float(np.mean(v)) if v else float("nan"))
            ctrl = {k: {p: round(float(np.nanmean(v)), 4) if v else None for p, v in d.items()} for k, d in ctl.items()}
            res[stem] = verdict(stem, tr, ctrl)
            print(stem, "pass" if res[stem]["pass"] else "fail", f"{time.time() - t0:.0f}s", flush=True)
    (OUT / "n1.json").write_text(json.dumps(res, indent=1, default=str))
    L = ["# N1 recovery leaders (round 14.5 A, task 5)", ""]
    for stem, r in res.items():
        L.append(f"## {stem}: {'PASS' if r['pass'] else 'FAIL'}")
        for per in ("design", "validation"):
            s = r[per]
            L.append(f"- {per}: trades {s.get('trades')}, days {s.get('days')}, mean R {s.get('mean_r')} (2x "
                     f"{s.get('mean_r_2x')}), p5 {s.get('boot_p5')}, PF {s.get('pf')}, win {s.get('win_pct')}% (BE "
                     f"{s.get('be_win_pct')}%), net {s.get('mean_net_pct')}%, >=3% {s.get('hit3_pct')}%, wo best5 "
                     f"{s.get('wo_best5')}, control a {s['ctrl_a']}, control b {s['ctrl_b']}")
            if per == "validation":
                L.append(f"  - by episode {s.get('by_episode')}; by year {s.get('by_year')}")
        L.append(f"- checks: design {r['design_checks']}; validation {r['validation_checks']}")
    (OUT / "n1.md").write_text("\n".join(L))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=5)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    main(a.draws, a.workers)
