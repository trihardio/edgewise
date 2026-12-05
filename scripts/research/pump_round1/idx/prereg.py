"""PRE-REGISTRATION, pump round 1, IDX agent (ideas I1 and I2). Written 2026-12-05 BEFORE any version was scored.
Every cell below is evaluated on TRAINING once (all of them are counted and logged, failures included); nothing outside
these grids is scored as a search version. Validation is touched only by the survivors the training rule picks.
What I had seen before writing this: counts of locked bars by year, counts of signal days by year for loose definitions,
and the sim-vs-engine equivalence test (test_sim.py). No trade outcome of any rule below.

WINDOWS (protocol, binding): training signals 2015-01-01..2020-12-31; validation signals 2021-01-01..2023-11-10 (the last
signal is 10 Nov because no bar on/after 2024-01-01 may be loaded and every trade must be able to finish: max hold 20
sessions + up to 5 sessions of entry wait + lock-blocked exits). Warm-up bars before 2015 are used for indicators only.

COSTS: IDX fees 0.15% buy / 0.25% sell; slippage per side = max(10 bps, one IDX tick / price) ("tick"; the app engine does a
flat 10 bps, reported as "flat" for finalists). 2x = fees and slippage doubled. Lots: per-share accounting, the demo
account (batch.demo_account, risk.yaml) re-sizes in 100-share lots.
LOCKS: a bar with high == low and a move >= 7% from the prior close. Entry: first bar after the signal that is not
up-locked, at its open, at most 5 bars of waiting, else dropped and counted. Sells (stop, rule, time) on a down-locked
bar wait for the first later bar not down-locked, at its open. One position per stock at a time (entry needs the previous
exit bar < entry bar). Stop = fill - distance, distance measured at the signal bar (DSL percent: p x close; DSL atr: m x ATR14).
FLOORS ("app"): close >= 5, mean(close*volume, 20 incl. signal bar) >= Rp 1 bn, min volume of the last 5 sessions > 0.
"strict": app AND the mean traded value of the 20 sessions BEFORE the signal bar >= Rp 1 bn (the stock was liquid before
the ignition). The pump rule / reviewed list is NOT used as a filter except where "gate" says so.
"""
from __future__ import annotations

import itertools

TRAIN = ("2015-01-01", "2020-12-31")
VAL = ("2021-01-01", "2023-11-10")
DRAWS = 200
SEED = 20261205

# ---- I1: buy the first ignition day of a gorengan pump, ride it, sell on the first sign of the turn ----------------
# signal bar t (closed): ret_t >= ret_min AND value_t / mean value of t-20..t-1 >= vmult_min AND floors AND
#   base:  none | tight = (max high of t-20..t-1)/(min low of t-20..t-1) - 1 <= 0.30        (a base before the pump)
#   gate:  none | first = not pump_expr[t-1] | inpump = pump_expr[t]  (pump_expr = backtest/pumps.py, exact copy)
#   gap:   none | <= 0.05 : skip the fill when open[fill bar] / close[t] - 1 > 0.05 (not chasing a gap)
I1_SIGNALS = {"ret_min": [0.08, 0.15], "vmult_min": [3, 8], "base": ["none", 0.30], "gate": ["none", "first", "inpump"],
              "gap": ["none", 0.05], "floor": ["app", "strict"]}
# ---- I2: buy the bounce after a pumped stock dumped ---------------------------------------------------------------
# signal bar t: green non-locked day: ret_t >= 0.02, bar t neither up- nor down-locked, ret_{t-1} <= 0 (first green day),
#   pkm_t = max over i in t-25..t-1 of close_i / lowest(low, 20)_i  >= pkm_min            (it was pumped)
#   dd_t  = close_{t-1} / max(close over t-25..t-1) - 1 <= dd_max                          (and dumped)
#   heavy5_t = number of sessions in t-5..t-1 with ret <= -6% (includes down-locked ones) >= heavy_min
#   volume: volume_t / mean(volume t-5..t-1) >= vr_min ;  floors
I2_SIGNALS = {"pkm_min": [1.6, 2.0], "dd_max": [-0.30, -0.40], "heavy_min": [2, 3], "vr_min": [1.0, 1.5],
              "floor": ["app", "strict"]}
# ---- exits (same grid shape for both ideas; I2 uses shorter holds) --------------------------------------------------
# stop: ("pct", p) distance p x close[t]  |  ("atr", m) distance m x ATR14[t]
# rule (decided on a close, sold at the next open): lowbreak = close < prior day's low | trail:x = close <= x below the highest
#   close since entry | sma:3 = close < 3-day mean of close.  Time exit: at the open after `tmax` sessions held.
# manage: plain | be (stop to entry + costs after +1R) | part_be (50% off at +1R, BE for the rest) | lock (BE at +1R, stop to +1R after +2R)
I1_EXITS = {"stop": [("pct", 0.08), ("atr", 2.0)], "rule": [("lowbreak",), ("trail:0.10",), ("sma:3",)], "tmax": [5, 15],
            "manage": ["plain", "be", "part_be", "lock"]}
I2_EXITS = {"stop": [("pct", 0.08), ("atr", 2.0)], "rule": [("lowbreak",), ("trail:0.10",), ("sma:3",)], "tmax": [3, 10],
            "manage": ["plain", "be", "part_be", "lock"]}

# ---- ladders for "one parameter step away" (robustness on survivors; neighbours are NOT search versions) -------------
LADDER = {"ret_min": [0.06, 0.08, 0.11, 0.15, 0.20], "vmult_min": [2, 3, 5, 8, 12], "base": [0.20, 0.30, 0.45],
          "gap": [0.03, 0.05, 0.08], "pct": [0.06, 0.08, 0.10, 0.12], "atr": [1.5, 2.0, 3.0],
          "tmax": [2, 3, 5, 8, 10, 15, 20], "trail": [0.06, 0.08, 0.10, 0.15], "sma": [3, 5],
          "pkm_min": [1.4, 1.6, 2.0, 2.5], "dd_max": [-0.20, -0.30, -0.40, -0.50], "heavy_min": [1, 2, 3, 4],
          "vr_min": [0.8, 1.0, 1.5, 2.0]}

# ---- training selection rule (pre-declared) -------------------------------------------------------------------------
# A version is a validation candidate if on TRAINING: >= 100 trades in >= 30 stocks, mean R >= +0.15, mean net % per trade
# >= +1.0, mean R positive in at least 4 of the 6 training years, and it beats >= 90% of 200 random draws in BOTH the any-day
# and the same-day check. Ranked by t-stat of mean R (clustered by entry day); at most 3 per idea, at most one per signal
# set (so no three near-copies). If fewer qualify, fewer go to validation; if none, the idea ends on training.
SEL = {"min_trades": 100, "min_stocks": 30, "min_mean_r": 0.15, "min_avg_pct": 1.0, "min_pos_years": 4, "min_pctile": 90.0,
       "max_per_idea": 3}
# ---- validation bar (protocol, binding) -----------------------------------------------------------------------------
# beat >= 95% of 200 draws in both checks; t >= 2.5 on mean R by entry day; mean R > 0 in each validation year (2021, 2022,
# 2023); mean R > 0 one parameter step away (every numeric neighbour on the ladders), without the best 3 symbols, without
# the best 3 months, at 2x costs. At most 2 finalists in total. Reported beside: win rate vs break-even win rate, trades a
# year, demo-account return and drawdown, average net % per trade against Rassam's swing target (>= 10-15%).

def grid(d: dict) -> list[dict]:
    keys = list(d)
    return [dict(zip(keys, v, strict=True)) for v in itertools.product(*d.values())]


def n_versions() -> dict[str, int]:
    return {"I1": len(grid(I1_SIGNALS)) * len(grid(I1_EXITS)), "I2": len(grid(I2_SIGNALS)) * len(grid(I2_EXITS))}


if __name__ == "__main__":
    print(n_versions())
