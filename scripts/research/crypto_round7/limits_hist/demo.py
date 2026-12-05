"""Demo account: the plans of pass 1 taken in time order by a 100,000 USDT paper account under config/risk.yaml.

Usage: demo.py <swing_k> <intraday_k>
Rules applied (read from config/risk.yaml, not typed here): risk_per_trade_pct of equity at the stop; position size cut so
the margin is at most max_position_pct of equity at max_leverage_crypto (the broker's risk.plan formula:
qty = min(risk / stop distance, equity * max_position_pct * leverage / price)); max_open_risk_pct over open positions AND
pending orders (the broker counts both); max_daily_loss_pct (no new order on a UTC day after realised losses reach it);
drawdown_halt_pct from the equity peak (no new orders for HALT_DAYS days, then the peak restarts: the yaml says "pause and
review", so the 30 days are this study's assumption). NOT applied: bucket caps, correlation clusters (the paper broker
skips them too, D-108). Plans made at the same bar are taken in a seeded random order (the bot's score ranking and
the picking agent are not modelled). Equity moves when a trade closes; one plan per coin per side at a time as in pass 1.
"""
import glob
import heapq
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script folder
import numpy as np
import pandas as pd
import yaml
from common import OUT, ROOT
from analyze import load

RISK = yaml.safe_load((ROOT / "config" / "risk.yaml").read_text(encoding="utf-8"))
ACC, POS = RISK["account"], RISK["position"]
START, HALT_DAYS = 100_000.0, 30


def account(d: pd.DataFrame, style: str, t_start: float | None = None) -> dict:
    a = f"L_{style}"
    d = d[d["t_dec"] >= t_start] if t_start else d
    rng = np.random.default_rng(7)
    d = d.assign(_k=rng.random(len(d))).sort_values(["t_dec", "_k"])
    cols = ["t_dec", "L", "dist0", f"{a}_filled", f"{a}_r", f"{a}_dist", f"{a}_exit_ts", f"{a}_end_ts"]
    risk_pct, max_pos, lev = float(ACC["risk_per_trade_pct"]) / 100, float(POS["max_position_pct"]) / 100, float(POS["max_leverage_crypto"])
    open_risk_cap, day_cap, dd_cap = float(ACC["max_open_risk_pct"]) / 100, float(ACC["max_daily_loss_pct"]) / 100, float(ACC["drawdown_halt_pct"]) / 100
    E, peak, halt_until = START, START, 0.0
    heap: list = []   # (end_ts, seq, risk$, pnl$)
    open_risk, seq = 0.0, 0
    day_loss: dict[int, float] = {}
    day_start: dict[int, float] = {}
    curve = [(d["t_dec"].iloc[0], E)]
    blocked = {"open_risk": 0, "daily_loss": 0, "halt": 0}
    n_tr, wins, rsum, risk_used, capped, halts = 0, 0, 0.0, [], 0, 0

    def settle(t: float) -> None:
        nonlocal E, peak, open_risk, halt_until, halts
        while heap and heap[0][0] <= t:
            end, _, rk, pnl = heapq.heappop(heap)
            open_risk -= rk
            E += pnl
            day = int(end // 86400)
            day_loss[day] = day_loss.get(day, 0.0) + pnl
            curve.append((end, E))
            peak = max(peak, E)
            if E < peak * (1 - dd_cap) and end >= halt_until:
                halt_until, peak, halts = end + HALT_DAYS * 86400, E, halts + 1

    for row in d[cols].itertuples(index=False):
        t = row.t_dec
        settle(t)
        day = int(t // 86400)
        day_start.setdefault(day, E)
        if t < halt_until:
            blocked["halt"] += 1
            continue
        if day_loss.get(day, 0.0) <= -day_cap * day_start[day]:
            blocked["daily_loss"] += 1
            continue
        L, dist0 = float(row.L), float(row.dist0)
        qty = min(risk_pct * E / dist0, E * max_pos * lev / L)
        rk = qty * dist0
        if open_risk + rk > open_risk_cap * E + 1e-9:
            blocked["open_risk"] += 1
            continue
        capped += qty < risk_pct * E / dist0 - 1e-12
        filled = bool(getattr(row, f"{a}_filled"))
        if filled:
            r, dist = float(getattr(row, f"{a}_r")), float(getattr(row, f"{a}_dist"))
            end, pnl = float(getattr(row, f"{a}_exit_ts")) + 3600, r * qty * dist
            n_tr += 1
            wins += r > 0
            rsum += r
            risk_used.append(rk / E)
        else:
            end, pnl = float(getattr(row, f"{a}_end_ts")), 0.0
        open_risk += rk
        seq += 1
        heapq.heappush(heap, (end, seq, rk, pnl))
    settle(float("inf"))
    cv = pd.DataFrame(curve, columns=["t", "e"]).sort_values("t")
    dd = float((cv["e"] / cv["e"].cummax() - 1).min())
    yrs = (cv["t"].iloc[-1] - cv["t"].iloc[0]) / (365.25 * 86400)
    return {"final": round(E, 0), "return%": round(100 * (E / START - 1), 1), "CAGR%": round(100 * ((E / START) ** (1 / yrs) - 1), 1) if E > 0 else -100.0,
            "maxDD%": round(100 * dd, 1), "trades": n_tr, "trades/yr": round(n_tr / yrs, 0), "win%": round(100 * wins / max(n_tr, 1), 1),
            "R/trade": round(rsum / max(n_tr, 1), 4), "avg risk%": round(100 * float(np.mean(risk_used)), 2) if risk_used else None,
            "capped by position size": int(capped), "halts": halts, "blocked": blocked, "years": round(yrs, 2)}


if __name__ == "__main__":
    ks = {"swing": int(sys.argv[1]), "intraday": int(sys.argv[2])}
    out = {}
    t0 = pd.Timestamp("2024-07-01", tz="UTC").timestamp()
    for kind, k in ks.items():
        d = load(kind, k)
        for side in ("long", "short"):
            x = d[d["side"] == side]
            for style in ("hold", "prot"):
                out[f"{kind}|{side}|{style}|2020+"] = account(x, style)
                out[f"{kind}|{side}|{style}|2024-07+"] = account(x, style, t0)
    (OUT / "demo_account.json").write_text(json.dumps(out, indent=1, default=float))
    for k_, v in out.items():
        print(k_, {x: v[x] for x in ("return%", "CAGR%", "maxDD%", "trades/yr", "R/trade", "halts")})
