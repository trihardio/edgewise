"""Self-checks of the harness (run before any design number is read):
1. engine entry.stop on crypto bars for a SHORT: a sell stop at the signal bar's low, filled two bars later, target hit;
   R checked against a hand computation; the placement replay finds the filled and the expired order.
2. real funding per trade with a partial at +1R, against a hand sum.
3. the G3 trade-by-trade level exit (run.run_level) leaves at the next open after the close under the signal's low.
4. leak check: Crash Rebound v2 and Squeeze on the top-100 design TRAIN window, honest vs (a) signal shifted one bar into the
   future (enter at the open of the signal bar itself) and (b) only signals whose entry bar closes up; (a) cannot help a
   rebound bought before the crash bar closes, so (b) is the leak that must score much better for Crash Rebound.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import run  # noqa: E402

from edgewise.backtest import batch  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402


def frame(rows):
    idx = pd.date_range("2021-01-01", periods=len(rows), freq="1D", tz="UTC")
    df = pd.DataFrame(rows, columns=["open", "high", "low", "close"], index=idx)
    df["volume"] = 1.0
    df.attrs["symbol"] = "BINANCE:SYNTHUSDT.P"
    return df


def sig_for(df, long=None, short=None, sd=10.0, exit_long=None):
    n = len(df)
    s = df.copy()
    s["long_entry"] = np.isin(np.arange(n), long or [])
    s["short_entry"] = np.isin(np.arange(n), short or [])
    s["long_score"] = s["short_score"] = 0.0
    s["exit_long"] = np.isin(np.arange(n), exit_long or [])
    s["exit_short"] = False
    s["early_long"] = s["early_short"] = False
    s["stop_dist"] = s["stop_dist_short"] = sd
    return s


def spec_with(raw_extra):
    import yaml
    raw = {"name": "t", "market": "crypto", "timeframe": "1d", "symbols": ["BINANCE:SYNTHUSDT.P"],
           "long": {"rules": ["close > 0"]}, "short": {"rules": ["close > 0"]},
           "exit": {"stop": {"type": "atr", "length": 14, "mult": 1}, "target": {"type": "rr", "value": 2}},
           "risk": {"initial_equity": 10000, "risk_per_trade_pct": 1, "max_position_pct": 100}, **raw_extra}
    p = lib.OUT / "tmp_specs" / f"selftest-{abs(hash(str(raw_extra))) % 10**8}.yaml"
    p.parent.mkdir(exist_ok=True)
    p.write_text(yaml.safe_dump(raw))
    return load_spec(str(p))


def test_stop_short():
    rows = [(100, 101, 99, 100), (100, 101, 98, 99), (99, 100, 95, 96),   # bar 2: signal, low 95
            (96.5, 99, 96, 98), (97, 98, 94, 94.5),                        # bar 3 no fill; bar 4 fills at 95
            (94, 95, 80, 81), (81, 82, 74, 75),                            # bar 6 hits the target
            (75, 76, 74.5, 75), (75, 76, 74.8, 75.5), (75.5, 77, 75, 76)]  # bar 7 signal, never filled
    df = frame(rows)
    s = spec_with({"entry": {"stop": {"within_bars": 2}}, "long": None})
    sig = sig_for(df, short=[2, 7])
    c = lib.costs("BINANCE:SYNTHUSDT.P")
    res = run.run_engine(s, df, "BINANCE:SYNTHUSDT.P", sig, c, None)
    t = res.trades
    assert len(t) == 1 and t.iloc[0]["side"] == "short" and t.iloc[0]["reason"] == "target", t
    e = 95 * (1 - 0.001)
    f = (e - 20) * (1 + 0.001)
    want = ((e - f) - e * 0.0005 - f * 0.0005) / 10
    assert abs(t.iloc[0]["entry"] - e) < 1e-9 and abs(t.iloc[0]["r"] - want) < 1e-6, (t.iloc[0]["r"], want)
    pl = run.replay_stop(sig, df, t, 2)
    assert [p["filled"] for p in pl] == [True, False] and res.meta["stop"]["placed"] == 2, (pl, res.meta)
    return round(float(t.iloc[0]["r"]), 6), round(want, 6)


def test_funding():
    rows = [(100, 101, 99, 100)] * 2 + [(100, 106, 99, 105), (105, 112, 104, 111), (111, 112, 110, 111)]
    df = frame(rows)
    t = pd.DataFrame([{"side": "long", "entry": 100.0, "stop": 95.0, "entry_time": df.index[1],
                       "exit_time": df.index[4], "partials": 1}])
    st = pd.date_range("2021-01-01", periods=16, freq="8h", tz="UTC")
    lib._FUND["SYNTHUSDT"] = pd.Series(0.001, index=st)
    got = lib.funding_r(t, "SYNTHUSDT", df, [{"at_r": 1, "pct": 50}])[0]
    # settlements in (day1 00:00, day4 00:00]: day1 08,16 (full) ; day2 00 (full: partial bar = day 2, from its open)
    # -> day2 00:00 is the partial bar's open: from then on half. Full: day1 08:00, 16:00 = 2; half: day2 00/08/16,
    # day3 00/08/16, day4 00:00 = 7 -> 2 + 3.5 = 5.5 settlements of 0.1% on entry 100 = 0.55 per unit; risk 5 -> -0.11R
    assert abs(got - (-0.11)) < 1e-9, got
    return round(float(got), 6)


def test_level_exit():
    rows = [(100, 101, 99, 100), (100, 101, 98, 99), (99, 100, 90, 95),   # bar 2 signal, low 90
            (95, 97, 94, 96), (96, 97, 91, 92), (92, 93, 88, 89),         # bar 5 closes 89 < 90
            (89, 90, 87, 88), (88, 89, 86, 87)]
    df = frame(rows)
    s = spec_with({"short": None, "exit": {"stop": {"type": "atr", "length": 14, "mult": 1}, "target": {"type": "none"}}})
    sig = sig_for(df, long=[2], sd=20.0)
    sig["lvl"] = df["low"]
    t = run.run_level(s, df, "BINANCE:SYNTHUSDT.P", sig, lib.costs("BINANCE:SYNTHUSDT.P"), None, "lvl")
    assert len(t) == 1 and t.iloc[0]["reason"] == "exit_rule" and t.iloc[0]["exit_time"] == df.index[6], t
    return str(t.iloc[0]["exit_time"].date())


def leak_check(path: str, coins: int = 80) -> dict:
    spec = load_spec(path)
    u = run.universe("CR")[:coins]
    res = {"honest": [], "leaked": [], "leaked_next_bar_up": []}
    for _g, sym, months in u:
        df = lib.bars(sym, "1d")
        if df is None:
            continue
        name = f"BINANCE:{sym}.P"
        for k, seg in enumerate(lib.segments(df, "1d", 50)):
            seg = seg.copy()
            seg.attrs["symbol"] = name
            s = batch.stock_spec(spec, "swing", name, 126, None, 105)
            sig = run.mask(run._REAL_BUILD(s, seg), months)
            nxt_up = (seg["close"].shift(-1) > seg["open"].shift(-1)).fillna(False).to_numpy()
            for tag, sg in (("honest", sig), ("leaked", sig.copy()), ("leaked_next_bar_up", sig.copy())):
                if tag == "leaked_next_bar_up":  # one bar of the future: keep only signals whose entry bar closes up
                    sg["long_entry"] = sg["long_entry"].to_numpy(bool) & nxt_up
                if tag == "leaked":
                    for col in ("long_entry", "stop_dist", "stop_dist_short", "long_score"):
                        sg[col] = sg[col].shift(-1).fillna(False if col == "long_entry" else np.nan)
                    sg["long_entry"] = sg["long_entry"].astype(bool)
                t = run.run_engine(s, seg, name, sg, lib.costs(name), None).trades
                if len(t):
                    t = t[t["entry_time"] < lib.TRAIN_END]
                    res[tag] += list(t["r"])
    return {k: (len(v), round(float(np.mean(v)), 4) if v else None) for k, v in res.items()}


if __name__ == "__main__":
    print("stop short R (engine, hand):", test_stop_short())
    print("funding R:", test_funding())
    print("level exit at:", test_level_exit())
    for p in ("crypto-crash-rebound-v2", "crypto-squeeze-breakout"):
        print("leak", p, leak_check(str(lib.ROOT / "strategies" / f"{p}.yaml")))
