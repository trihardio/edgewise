"""Does engine.py give the paper broker's answer? Random 1h candle paths are fed to the broker's own _walk_order and
_walk_position (forwardtest/broker.py, as shipped) and to engine.run_limit, hold (no guard) and protect (broker.guard_cfg());
fills, exit bar, exit reason and R are compared. Funding is off on both sides (the engine uses the real archive, the broker a
flat rate); the broker has no limit-fill slippage, nor does the engine."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script folder
import numpy as np
from common import ROOT  # noqa: F401
from engine import Bars, Cost, run_limit

from edgewise.backtest.engine import Costs
from edgewise.forwardtest import broker

rng = np.random.default_rng(3)
G = broker.guard_cfg()
FEE, SLIP = 0.0005, 0.001
bc = Costs(FEE * 100, FEE * 100, SLIP * 1e4, 0.0, 0.0)
ec = Cost(FEE, SLIP)
STEP, T0 = 3600, 1_700_000_000
bad, tot, filled = [], 0, 0
for n in range(4000):
    nb = int(rng.integers(30, 120))
    vol = 0.012 * rng.uniform(0.5, 2)
    c = 100 * np.exp(np.cumsum(rng.normal(0, vol, nb)))
    o = np.concatenate([[100.0], c[:-1]]) * np.exp(rng.normal(0, vol * 0.1, nb))
    h = np.maximum(o, c) * np.exp(np.abs(rng.normal(0, vol * 0.5, nb)))
    lo = np.minimum(o, c) * np.exp(-np.abs(rng.normal(0, vol * 0.5, nb)))
    ts = [T0 + STEP * i for i in range(nb)]
    rows = list(zip(ts, o, h, lo, c))
    side = "long" if rng.random() < 0.5 else "short"
    sgn = 1 if side == "long" else -1
    atr = 100 * vol * 1.3
    L = 100 - sgn * rng.uniform(0.25, 2) * atr
    stop = L - sgn * rng.uniform(1, 2.5) * atr
    target = L + sgn * rng.choice([2, 3]) * abs(L - stop)
    expires = ts[0] + 10 * STEP  # bars 0..9 can fill (the plan bar is the one before bar 0)
    for style, guard in (("hold", None), ("prot", G)):
        state = broker._blank()
        order = {"id": "x", "symbol": "BINANCE:TESTUSDT.P", "market": "crypto", "side": side, "type": "limit", "price": L, "ref": L,
                 "stop": stop, "target": target, "qty": 1.0, "lots": None, "currency": "USDT", "created": ts[0] - 60, "leverage": 1.0,
                 "tier": {}, "sized": {}, "setup": {"bot": True}, "anchor": None, "exits": None, "expires": expires}
        state["orders"].append(order)
        now = ts[-1] + 10 * STEP
        broker._walk_order(state, order, rows, STEP, now, bc)
        for p in list(state["positions"]):
            broker._walk_position(state, p, rows, STEP, now, bc, math.inf, guard)
        r = run_limit(sgn, L, stop, target, 0, expires, Bars(ts, list(o), list(h), list(lo), list(c), STEP), ec, guard)
        tot += 1
        if state["trades"]:
            t = state["trades"][0]
            filled += 1
            ok = r["filled"] and abs(r["r"] - t["r"]) < 1e-6 and r["exit_ts"] == t["closed"]
            if not ok:
                bad.append((n, style, "trade", t["r"], r.get("r"), t["closed"], r.get("exit_ts"), t["reason"], r.get("reason")))
        elif state["positions"]:  # still open at the end of the path: the engine marks it at the last close
            ok = r["filled"] and r["reason"] == 2
            if not ok:
                bad.append((n, style, "open", r))
        else:
            u = state["unfilled"]
            ok = not r["filled"] and bool(u) and r["why"] == u[0]["reason"] and abs(r["end_ts"] - u[0]["ended"]) < 1
            if not ok:
                bad.append((n, style, "unfilled", u[0]["reason"] if u else None, r))
print(f"{tot} runs (hold and protect, long and short); filled {filled}; mismatches {len(bad)}")
for b in bad[:5]:
    print(b)
