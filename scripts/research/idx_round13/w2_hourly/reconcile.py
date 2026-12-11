"""Reconcile sim.py against the official engine on an existing strategy (market entries, no locks): same trades?"""
from __future__ import annotations

import json
import warnings

import numpy as np

warnings.filterwarnings("ignore")
from data import OUT, ROOT, annotate, raw_bars  # noqa: E402
from edgewise.backtest import batch, engine  # noqa: E402
from edgewise.strategies.spec import build_signals, load_spec  # noqa: E402
from sim import Arr, run_orders  # noqa: E402

CODES = ["BBRI", "BBCA", "BMRI", "TLKM", "ASII", "ANTM", "ADRO", "MDKA", "GOTO", "BBNI", "PTBA", "UNVR", "INCO",
         "MEDC", "AMMN", "BRPT", "CUAN", "PGAS", "ICBP", "INKP"]


def parent_orders(sspec, df, a):
    sig = build_signals(sspec, df)
    le = sig["long_entry"].to_numpy(bool)
    sd = sig["stop_dist"].to_numpy(float)
    xl = np.asarray(sig["exit_long"], bool)
    ts, so = sspec.exit.get("time_stop_bars"), sspec.exit.get("soft_time_stop_bars")
    return [{"i": i, "kind": "open", "stop_dist": sd[i], "exit_when": xl, "tstop": ts, "soft": so}
            for i in np.flatnonzero(le) if np.isfinite(sd[i]) and sd[i] > 0]


if __name__ == "__main__":
    res = {}
    for name in ("idx-intraday-rsi2-snapback-v3", "idx-intraday-sweep-reclaim-v3"):
        spec = load_spec(ROOT / "strategies" / f"{name}.yaml")
        n_eng = n_sim = match = 0
        dmax = 0.0
        for code in CODES:
            df = raw_bars(code, "live")
            if df is None:
                continue
            bpd = batch.bars_per_day(df)
            ss = batch.stock_spec(spec, "intraday", f"IDX:{code}", 15 * bpd, soft_bars=5 * bpd)
            r = engine.run(ss, df, f"IDX:{code}")
            et = r.trades
            a = annotate(df, "live")
            a["pc"] = np.nan  # no locks in this check
            rows = [x for x in run_orders(Arr(a), parent_orders(ss, df, a), locks=False) if x["filled"]]
            n_eng += len(et)
            n_sim += len(rows)
            if len(et):
                eng = {(t.entry_time, t.exit_time): t.r for t in et.itertuples()}
                for x in rows:
                    key = (x["entry_time"], x["exit_time"])
                    if key in eng:
                        match += 1
                        dmax = max(dmax, abs(eng[key] - x["R"]))
        res[name] = {"engine_trades": n_eng, "sim_trades": n_sim, "same_entry_exit": match, "max_abs_dR": dmax}
        print(name, res[name])
    (OUT / "reconcile.json").write_text(json.dumps(res, indent=1, default=str))
