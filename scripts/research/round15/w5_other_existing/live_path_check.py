"""Does the regime gate hold in the live scan path? Replay scan.evaluate (the live scan's own row builder) and the bot's
own `candidates()` on the last session of W1's panel (2026-12-11, IHSG label bear), for the 7 gated dailies.

1. gate rows: with `regime("idx") > 0` in the YAML and the label -1, does any row say fired? (must be none)
2. near-miss rows: rows that did not fire because ONLY the regime gate failed (and the others): how many stocks, and are
   they offered by bot.candidates with the IDX config (near_miss on, min_rr 0)?
3. the staleness rule: sessions of IDX history whose label an intraday bar would read as NaN (previous session > 5 days).
usage: live_path_check.py [--workers 4] -> out/live_path.json"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
W1 = ROOT / "scripts/research/round14/w1_idx_bear"
sys.path.insert(0, str(W1))
sys.path.insert(0, str(ROOT / "src"))
import regime_table as RT  # noqa: E402

C1 = sys.modules["common"]
OUT = HERE / "out"
SPECS = RT.STRATS if "--specs" not in sys.argv else sys.argv[sys.argv.index("--specs") + 1].split(",")
TAG = "" if "--specs" not in sys.argv else "_" + sys.argv[sys.argv.index("--specs") + 1].split(",")[0]
G: dict = {}


def init() -> None:
    import time as _t

    from edgewise.data import regime as rg
    from edgewise.strategies.spec import load_spec
    d = pd.read_csv(ROOT / "scripts/research/round14/regimes_idx.csv", index_col=0, parse_dates=True)
    d.index = d.index.tz_convert(None).normalize()
    rg._MEMO["idx"] = (d["close"].astype(float), _t.monotonic() + 1e9)
    G["specs"] = {s: load_spec(ROOT / "strategies" / f"{s}.yaml") for s in SPECS}


def job(sym: str) -> list[dict]:
    from edgewise.screener import scan
    d = C1.panel()[sym]
    d = d[["open", "high", "low", "close", "volume"]].tail(900).copy()
    if len(d) < 60 or d["volume"].iloc[-1] <= 0:
        return []
    d.attrs["symbol"] = sym
    d.attrs["ppy"] = 242
    rows = []
    for stem, spec in G["specs"].items():
        try:
            found = scan.evaluate(spec, d, ("long",), scan.MIN_SHARE)
        except Exception as e:  # noqa: BLE001
            rows.append({"symbol": sym, "spec": stem, "error": f"{type(e).__name__}: {str(e)[:80]}"})
            continue
        for c in found:
            rows.append({"symbol": sym, "spec": f"strategies/{stem}.yaml", "side": c["side"], "fired": c["fired"],
                         "share": c["share"], "met": c["met"], "total": c["total"], "missing": c["missing"],
                         "bar_time": str(d.index[-1].date()), "rr": 2.0, "score": c["share"]})
    return rows


def main() -> None:
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    pan = C1.panel()
    last = max(d.index[-1] for d in pan.values())
    syms = sorted(s for s, d in pan.items() if d.index[-1] == last)
    t0 = time.time()
    rows = []
    with ProcessPoolExecutor(workers, initializer=init) as ex:
        for r in ex.map(job, syms, chunksize=8):
            rows += r
    df = pd.DataFrame(rows)
    err = df[df.get("error").notna()] if "error" in df else pd.DataFrame()
    df = df[df.get("error").isna()] if "error" in df else df
    gate = lambda m: any(str(x).startswith('regime("idx")') for x in m)  # noqa: E731
    df["gate_missing"] = df["missing"].map(gate)
    df["only_gate"] = df["missing"].map(lambda m: len(m) == 1 and gate(m))
    out = {"last_session": str(last.date()), "stocks_scanned": len(syms), "errors": len(err),
           "label_on_last_session": float(C1.regimes()["regime"].map({"bull": 1, "mixed": 0, "bear": -1}).iloc[-1]),
           "rows": len(df), "fired_rows": int(df["fired"].sum()), "by_spec": {}}
    for s, g in df.groupby("spec"):
        out["by_spec"][s] = {"rows": len(g), "fired": int(g["fired"].sum()), "rows_missing_the_gate": int(g["gate_missing"].sum()),
                             "rows_missing_only_the_gate": int(g["only_gate"].sum()),
                             "stocks_missing_only_the_gate": int(g[g["only_gate"]]["symbol"].nunique())}
    # the bot: what its candidates() offers from these rows (IDX config: near_miss on, min_rr 0)
    from edgewise.forwardtest import bot
    jobs = [{"kind": "swing", "started": 0, "finished": 0, "result": {"rows": df.drop(columns=["gate_missing", "only_gate"]).to_dict("records")}}]
    n_fired, cands = bot.candidates(jobs, set(), set(), {"min_rr": 0, "near_miss": True})
    near = [c for c in cands if c["order"] == "near_miss"]
    out["bot_candidates"] = {"fired": n_fired, "offered": len(cands), "near_miss_offered": len(near),
                             "near_miss_only_gate_missing": int(sum(gate(c["row"]["missing"]) for c in near)),
                             "near_miss_by_spec": pd.Series([c["row"]["spec"] for c in near]).value_counts().to_dict()}
    # same, near_miss off
    n2, c2 = bot.candidates(jobs, set(), set(), {"min_rr": 0, "near_miss": False})
    out["bot_candidates_near_miss_off"] = {"offered": len(c2)}
    # staleness: intraday bars after a closure of more than 5 days read NaN (data/regime.py STALE_DAYS)
    idx = C1.regimes().index
    gap = pd.Series(idx[1:] - idx[:-1], index=idx[1:]).dt.days
    long_gap = gap[gap > 5]
    out["stale_sessions"] = {"count_since_2000": int(len(long_gap)), "since_2020": int((long_gap.index >= "2020-01-01").sum()),
                             "dates_since_2024": [str(d.date()) for d in long_gap.index if d >= pd.Timestamp("2024-01-01")]}
    json.dump(out, open(OUT / f"live_path{TAG}.json", "w"), indent=1, default=str)
    print(json.dumps({k: out[k] for k in ("stocks_scanned", "rows", "fired_rows", "bot_candidates", "bot_candidates_near_miss_off")}), f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
