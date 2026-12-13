"""IDX daily book at different liquidity floors (PREREG L0-L3 against the 5 bn base): design accounts choose, one
validation read for the chosen, the coverage check L0 on both periods, the trades below Rp 5 bn, the live universe.
Reads out/daily_floor_<F>.parquet. Writes out/daily_floor_report.json and .md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

SPLIT = pd.Timestamp("2018-01-01")
ORDER = ["idx-52w-high-hold-v10", "idx-52w-high-hold-alt-v4", "idx-calm-uptrend-v5", "idx-elliott-wave3-swing-v11",
         "idx-near-high-squeeze-release-momentum", "idx-turtle-breakout-sweep", "idx-foreign-accumulation"]
FLOORS = {"L0": 1e8, "L1": 1e9, "L2": 2e9, "base": 5e9, "L3": 1e10}


def load(f: float) -> pd.DataFrame:
    t = pd.read_parquet(C.OUT / f"daily_floor_{f:g}.parquet")
    t = t[~t["entry_up_locked"] & (t["reason"] != "end_of_data")].copy()  # W1 / 14.5 drops
    t["entry_time"] = pd.to_datetime(t["entry_day"]).dt.tz_localize("UTC")
    t["exit_time"] = pd.to_datetime(t["exit_day"]).dt.tz_localize("UTC")
    t["sig_day"] = pd.to_datetime(t["sig_day"])
    return t


def acct(t: pd.DataFrame, per: str, k: float) -> dict:
    a = t[(t.k == k) & ((t.sig_day < SPLIT) if per == "design" else (t.sig_day >= SPLIT))]
    a = C.one_position_a_stock(a, ORDER)
    res = C.account(a, 100_000_000, 100, "idx")
    res["rule_trades"] = len(a)
    res["mean_r"] = round(float(a.r.mean()), 3) if len(a) else None
    res["mean_pct"] = round(float(a.pct.mean()), 2) if len(a) else None
    return res


def stats(t: pd.DataFrame, per: str) -> dict:
    a1 = t[(t.k == 1.0) & ((t.sig_day < SPLIT) if per == "design" else (t.sig_day >= SPLIT))]
    a2 = t[(t.k == 2.0) & ((t.sig_day < SPLIT) if per == "design" else (t.sig_day >= SPLIT))]
    s = C.summary(a1, None, r2=a2["r"].to_numpy(float))
    s["mean_pct_2x"] = round(float(a2.pct.mean()), 2) if len(a2) else None
    return s


def main() -> None:
    T = {n: load(f) for n, f in FLOORS.items()}
    rep: dict = {"design": {}}
    for n, t in T.items():  # DESIGN only for every floor
        rep["design"][n] = {"acct_1x": acct(t, "design", 1.0), "acct_2x": acct(t, "design", 2.0), "stats": stats(t, "design")}
    cands = ["L1", "L2", "L3"]
    chosen = max(cands, key=lambda n: rep["design"][n]["acct_2x"]["return_pct"])
    base_d = rep["design"]["base"]["acct_2x"]["return_pct"]
    rep["chosen"] = chosen if rep["design"][chosen]["acct_2x"]["return_pct"] > base_d else "base (no candidate beats it on design)"
    rep["validation"] = {}
    for n in ("base", "L0", chosen):  # the single validation read + the coverage check + the unchanged comparison
        t = T[n]
        rep["validation"][n] = {"acct_1x": acct(t, "validation", 1.0), "acct_2x": acct(t, "validation", 2.0), "stats": stats(t, "validation")}
    # trades below Rp 5 bn (in the 0.1 bn run, not in the 5 bn run): both periods, the coverage check
    key = ["strategy", "k", "sym", "sig_day"]
    m = T["L0"].merge(T["base"][key].assign(_in=1), on=key, how="left")
    below = m[m["_in"].isna()]
    rep["below_5bn"] = {}
    for per in ("design", "validation"):
        a = below[(below.sig_day < SPLIT) if per == "design" else (below.sig_day >= SPLIT)]
        a1, a2 = a[a.k == 1.0], a[a.k == 2.0]
        rep["below_5bn"][per] = C.summary(a1, None, r2=a2["r"].to_numpy(float)) | {"mean_pct_2x": round(float(a2.pct.mean()), 2)}
        rep["below_5bn"][per]["by_strategy"] = {s: {"n": int(len(g)), "mean_r": round(float(g.r.mean()), 3)} for s, g in a1.groupby("strategy")}
    # live universe: stocks that traded in the last 20 sessions of W1's panel, by 20-session value traded
    import importlib.util
    sp = importlib.util.spec_from_file_location("w1common", C.ROOT / "scripts/research/round14/w1_idx_bear/common.py")
    w1 = importlib.util.module_from_spec(sp)
    sys.modules["w1common"] = w1
    sp.loader.exec_module(w1)
    pan = w1.panel()
    last = max(d.index[-1] for d in pan.values())
    val = {}
    for s, d in pan.items():
        if d.index[-1] == last and (d["volume"].tail(20) > 0).any():
            val[s] = float((d["close"] * d["volume"]).tail(20).mean())
    v = pd.Series(val)
    rep["live_universe"] = {"last_session": str(last.date()), "stocks_traded_20_sessions": int(len(v)),
                            **{f"value20_ge_{x:g}": int((v >= x).sum()) for x in (1e8, 1e9, 2e9, 5e9, 1e10)}}
    json.dump(rep, open(C.OUT / "daily_floor_report.json", "w"), indent=1, default=str)
    L = ["# IDX daily book at liquidity floors (Rp 100 m, 1% risk, config/risk.yaml, one position a stock, 50 orders median)", ""]
    L += ["## Design (signals before 2018): the choice among L1/L2/L3 (highest 2x return) against base",
          "| floor | rule trades 1x | mean R | return 1x / 2x | maxDD 1x | design p5 mean R |", "|---|---|---|---|---|---|"]
    for n in ("L0", "L1", "L2", "base", "L3"):
        d = rep["design"][n]
        L.append(f"| {n} {FLOORS[n]:g} | {d['acct_1x']['rule_trades']} | {d['acct_1x']['mean_r']} | {d['acct_1x']['return_pct']} / {d['acct_2x']['return_pct']} | "
                 f"{d['acct_1x']['max_drawdown_pct']} | {d['stats'].get('p5')} |")
    L += ["", f"chosen: {rep['chosen']}", "", "## Validation (2018 on): base, L0 coverage check, chosen",
          "| floor | rule trades | mean R [2x] | mean % | return 1x / 2x | maxDD 1x / 2x | return p5..p95 1x |", "|---|---|---|---|---|---|---|"]
    for n, d in rep["validation"].items():
        L.append(f"| {n} {FLOORS[n]:g} | {d['acct_1x']['rule_trades']} | {d['stats'].get('mean_r')} [{d['stats'].get('mean_r_2x')}] | {d['stats'].get('mean_pct')} | "
                 f"{d['acct_1x']['return_pct']} / {d['acct_2x']['return_pct']} | {d['acct_1x']['max_drawdown_pct']} / {d['acct_2x']['max_drawdown_pct']} | "
                 f"{d['acct_1x'].get('return_p5')}..{d['acct_1x'].get('return_p95')} |")
    L += ["", "## Trades below Rp 5 bn a session (in the 0.1 bn run, not in the 5 bn run)",
          "| period | trades | mean R [2x] | win (BE) | PF | mean % | p5 |", "|---|---|---|---|---|---|---|"]
    for per, s in rep["below_5bn"].items():
        L.append(f"| {per} | {s['trades']} | {s['mean_r']} [{s.get('mean_r_2x')}] | {s['win']:.0%} ({s['be_win']:.0%}) | {s['pf']} | {s['mean_pct']} | {s['p5']} |")
    L += ["", f"Live universe ({rep['live_universe']['last_session']}): {rep['live_universe']}"]
    (C.OUT / "daily_floor_report.md").write_text("\n".join(L))
    print(rep["chosen"], rep["live_universe"])


if __name__ == "__main__":
    main()
