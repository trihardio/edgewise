"""Method item 9: reconcile sim.walk with edgewise.backtest.engine.run on shared trades.

Same 15m bars (SOLUSDT, AVAXUSDT, DOGEUSDT, 2022), same rule (volume burst bar: long close > open, short close < open,
volume > 3 x sma(volume, 96)), same costs (taker 0.05% a side, 10 bps slippage, funding 0 on both sides), ticks 0
(the engine's crypto tick). Cases: market entry; stop entry live 2 bars; market entry with break-even at +1R; market
entry with a 50% partial at +1R. Writes out/reconcile.md."""
from __future__ import annotations

import numpy as np
import pandas as pd
import yaml

import common as C
import sim
from run15 import dedup
from edgewise.backtest import engine
from edgewise.strategies.spec import load_spec

BASE = {
    "name": "w2 reconcile", "summary": "reconcile", "status": "idea", "market": "crypto", "timeframe": "15m",
    "symbols": ["BINANCE:SOLUSDT"], "start": "2022-01-01", "end": None,
    "indicators": {"vavg": "sma(volume, 96)"},
    "long": {"rules": ["close > open", "volume > 3 * vavg"]},
    "short": {"rules": ["close < open", "volume > 3 * vavg"]},
    "exit": {"stop": {"type": "percent", "value": 1}, "target": {"type": "rr", "value": 2.0}, "time_stop_bars": 16},
    "risk": {"initial_equity": 100000, "risk_per_trade_pct": 0.5, "max_position_pct": 10000},
    "costs": {"fee_pct": 0.05, "slippage_bps": 10, "lot_size": 0},
}
CASES = {"E1": ({}, {}), "E3": ({"entry": {"stop": {"within_bars": 2}}}, {}),
         "E1+BE": ({}, {"manage": {"breakeven_at_r": 1}}), "E1+partial": ({}, {"manage": {"partials": [{"at_r": 1, "pct": 50}]}})}


def main() -> None:
    C.funding_sum = lambda sym, t0, t1: (np.zeros(len(t0)), np.zeros(len(t0), bool))
    lines = ["# Simulator vs engine reconciliation", ""]
    for name, (top, ex) in CASES.items():
        rows = []
        for sym in ("SOLUSDT", "AVAXUSDT", "DOGEUSDT"):
            d = C.load15(sym)
            d = d[(d.index >= "2022-01-01") & (d.index < "2023-01-01") & ~d["filled"]]
            d = d[d["seg"] == d["seg"].iloc[-1]]
            spec_d = {**BASE, **top, "exit": {**BASE["exit"], **ex}}
            p = C.OUT / f"reconcile_{name.replace('+', '_')}.yaml"
            p.write_text(yaml.safe_dump(spec_d, sort_keys=False))
            spec = load_spec(str(p))
            df = d[["open", "high", "low", "close", "volume"]].copy()
            df.attrs["symbol"] = f"BINANCE:{sym}"
            res = engine.run(spec, df, f"BINANCE:{sym}", costs=engine.Costs(0.05, 0.05, 10.0, 0.0, 0.0))
            et = res.trades
            # my side: same signals, same walk
            vavg = d["volume"].rolling(96).mean()
            lo = (d["close"] > d["open"]) & (d["volume"] > 3 * vavg)
            sh = (d["close"] < d["open"]) & (d["volume"] > 3 * vavg)
            idx = np.flatnonzero((lo | sh).to_numpy())
            side = np.where(lo.to_numpy()[idx], 1.0, -1.0)
            dist = d["close"].to_numpy()[idx] * 0.01
            bars = {"o": d["open"].to_numpy(), "h": d["high"].to_numpy(), "l": d["low"].to_numpy(),
                    "c": d["close"].to_numpy(), "tick": np.zeros(len(d)), "seg": np.zeros(len(d), int), "t": d.index.asi8}
            et_ = "E3" if name == "E3" else "E1"
            live = 2 if name == "E3" else 0
            r = sim.walk(bars, sym, idx, side, dist, et_, H=16, live=live, be=name == "E1+BE",
                         partial=name == "E1+partial")
            keep = dedup(idx, r["ok"], r["filled"], r["x"], live, et_) & r["filled"]
            mine = pd.DataFrame({"entry_time": d.index[r["f"][keep]], "r_sim": r["R"][keep],
                                 "x_sim": d.index[np.maximum(r["x"][keep], 0)]})
            j = et[["entry_time", "exit_time", "r"]].merge(mine, on="entry_time", how="outer", indicator=True)
            j["sym"] = sym
            rows.append(j)
        a = pd.concat(rows)
        both = a[a["_merge"] == "both"]
        diff = (both["r_sim"] - both["r"]).abs()
        lines.append(f"## {name}\nengine trades {int(a['_merge'].isin(['both', 'left_only']).sum())}, simulator trades "
                     f"{int(a['_merge'].isin(['both', 'right_only']).sum())}, matched {len(both)}; same exit bar "
                     f"{(both['exit_time'] == both['x_sim']).mean():.1%}; max |R diff| {diff.max():.2e}; mean R engine "
                     f"{both['r'].mean():+.4f}, simulator {both['r_sim'].mean():+.4f}\n")
    (C.OUT / "reconcile.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
