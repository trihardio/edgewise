"""Controls for the US exit change (gap drift, time stop 20 -> 40): forced entries through the official engine.
(a) the same stock, random bars where the batch filter rules hold (price, liquidity, no pump), as many as the real
    trades of that stock in the period;  (b) the same signal day on a random other Nasdaq-100 stock where its filter
    rules hold.  Each draw is run with BOTH exits (unchanged and E2) so the uplift E2 - U on random entries can be
    compared with the uplift on the real signals (is the longer hold the signal's edge or just the drift of a basket
    of survivors?). Also 5x costs for the real signals. 40 seeds, 1x costs.
usage: us_controls.py -> out/us_controls.json"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import us_run as U  # noqa: E402
from edgewise.backtest import batch, engine  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402

SEEDS = 40
RULE = "gap-drift"
SPLIT = pd.Timestamp("2018-01-01")
G: dict = {}


def init() -> None:
    U.init()
    G["spec"] = {v: U.G["specs"][(RULE, v)] for v in ("U", "E2")}
    G["spec"]["E4"] = load_spec(U.SPECDIR / "nasdaq-gap-drift-E4.yaml")


def prep(sym: str) -> dict | None:
    df = pd.read_parquet(U.BARS / f"NASDAQ-{sym}_1d.parquet")[["open", "high", "low", "close", "volume"]]
    df.attrs["symbol"] = f"NASDAQ:{sym}"
    if len(df) < batch.MIN_BARS:
        return None
    cap, soft = batch.MODES["swing"]["cap_days"], batch.MODES["swing"]["soft_days"]
    d = {"df": df, "days": pd.DatetimeIndex(df.index).tz_convert(None).normalize()}
    for v, spec in G["spec"].items():
        ss = batch.stock_spec(spec, "swing", f"NASDAQ:{sym}", cap, U.G["rules"], soft)
        sig = U._orig_build(ss, df)
        n_own = len(spec.long.rules)
        ok = np.ones(len(df), bool)
        for k in range(n_own, len(ss.long.rules)):  # the batch filter rules only (not the trigger)
            ok &= sig[f"long_rule::{k}"].to_numpy(bool)
        d[v] = {"ss": ss, "sig": sig, "filt": ok}
    return d


def forced(d: dict, v: str, idx: list[int], k: float = 1.0) -> pd.DataFrame:
    f = np.zeros(len(d["df"]), bool)
    f[idx] = True
    s2 = d[v]["sig"].copy()
    s2["long_entry"] = f
    U._CUR["sig"] = s2
    try:
        ss = d[v]["ss"]
        costs = engine.Costs.from_spec(ss)
        t = engine.run(ss, d["df"], d["df"].attrs["symbol"], costs=costs.scaled(k) if k != 1.0 else costs).trades
    finally:
        U._CUR["sig"] = None
    return t


VARS = ("U", "E2", "E4")


def main() -> None:
    init()
    t = pd.read_pickle(C.OUT / "us_trades.pkl")
    t = pd.concat([t, pd.read_pickle(C.OUT / "us_gap_extra.pkl").query("variant == 'E4'")], ignore_index=True)
    t["sig_day"] = pd.to_datetime(t["sig_day"])
    syms = sorted(t[t.rule == RULE].sym.unique())
    D = {s: p for s in syms if (p := prep(s)) is not None}
    out = {}
    for period in ("design", "validation"):
        m = (t.sig_day < SPLIT) if period == "design" else (t.sig_day >= SPLIT)
        real = {v: t[m & (t.rule == RULE) & (t.variant == v) & (t.gate == "all") & (t.k == 1.0)] for v in VARS}
        up_real = {v: float(real[v].r.mean() - real["U"].r.mean()) for v in ("E2", "E4")}
        sig_pos = {s: [i for i in np.flatnonzero(D[s]["U"]["sig"]["long_entry"].to_numpy(bool))
                       if (D[s]["days"][i] < SPLIT) == (period == "design")] for s in D}
        n_by = {s: len(v) for s, v in sig_pos.items() if len(v)}
        by_day: dict = {}
        for s in D:
            for i in np.flatnonzero(D[s]["U"]["filt"]):
                if (D[s]["days"][i] < SPLIT) == (period == "design"):
                    by_day.setdefault(D[s]["days"][i], []).append(s)
        res = {"real": {v: {"n": len(x), "mean_r": round(float(x.r.mean()), 3)} for v, x in real.items()},
               "uplift_real": {v: round(u, 3) for v, u in up_real.items()}}
        for name in ("a", "b"):
            means = {v: [] for v in VARS}
            for seed in range(SEEDS):
                rng = np.random.default_rng(1700 + seed)
                picks: dict[str, list[int]] = {}
                if name == "a":
                    for s, n in n_by.items():
                        pool = [i for i in np.flatnonzero(D[s]["U"]["filt"]) if (D[s]["days"][i] < SPLIT) == (period == "design")]
                        if pool:
                            picks[s] = [int(x) for x in rng.choice(pool, size=min(n, len(pool)), replace=False)]
                else:
                    for s, ids in sig_pos.items():
                        for i in ids:
                            day = D[s]["days"][i]
                            cand = [x for x in by_day.get(day, []) if x != s]
                            if cand:
                                s2 = cand[int(rng.integers(len(cand)))]
                                picks.setdefault(s2, []).append(int(np.flatnonzero(D[s2]["days"] == day)[0]))
                rs = {v: [] for v in VARS}
                for s, idx in picks.items():
                    for v in VARS:
                        tt = forced(D[s], v, idx)
                        if len(tt):
                            rs[v] += tt["r"].tolist()
                if all(rs[v] for v in VARS):
                    for v in VARS:
                        means[v].append(float(np.mean(rs[v])))
            o = {f"{v}_mean_r": round(float(np.mean(means[v])), 3) for v in VARS}
            for v in ("E2", "E4"):
                upl = np.array(means[v]) - np.array(means["U"])
                o[f"{v}_uplift_mean"] = round(float(upl.mean()), 3)
                o[f"{v}_uplift_p5_p95"] = [round(float(np.percentile(upl, 5)), 3), round(float(np.percentile(upl, 95)), 3)]
                o[f"{v}_share_seeds_uplift_ge_real"] = round(float(np.mean(upl >= up_real[v])), 3)
                o[f"{v}_share_seeds_mean_ge_real"] = round(float(np.mean(np.array(means[v]) >= real[v].r.mean())), 3)
            res[name] = o
        out[period] = res
        print(period, json.dumps(res), flush=True)
    c5 = {}
    for v in VARS:
        rows = []
        for s, d in D.items():
            idx = [int(i) for i in np.flatnonzero(d[v]["sig"]["long_entry"].to_numpy(bool))]
            if idx:
                tt = forced(d, v, idx, k=5.0)
                if len(tt):
                    rows.append(tt.assign(sig_day=d["days"][d["df"].index.get_indexer(tt["entry_time"]) - 1], sym=s))
        a = pd.concat(rows)
        for per, mm in (("design", a.sig_day < SPLIT), ("validation", a.sig_day >= SPLIT)):
            c5[f"{v}_{per}"] = {"n": int(mm.sum()), "mean_r": round(float(a[mm].r.mean()), 3), "mean_pct": round(float(a[mm].pct.mean()), 2)}
    out["costs_5x"] = c5
    json.dump(out, open(C.OUT / "us_controls.json", "w"), indent=1)
    print(c5)


if __name__ == "__main__":
    main()
