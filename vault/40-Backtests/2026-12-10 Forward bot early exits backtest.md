---
type: backtest
strategy: "Forward bot early exits: 10 rules on the bot's level-limit plans, 6 on the IDX bot's 52w trades"
symbols: ["point-in-time top 250 Binance coins (D-157 plans)", "IDX stocks traded by 52w v10 and 52w Alt v4", "the paper ledger's crypto trades"]
timeframe: 1h (intraday plans), 1d (swing plans, IDX)
period: 2020-01-01 → 2026-11-30 (design plans 2020-01 → 2024-06; holdout 2024-07 → 2026-11, read once for swing B1 only; IDX design entries 2021-2024, test not read; live ledger 2026-11-28 → 2026-12-09)
engine: round 10's walk2 (crypto_round10/limit_plans/lib.py) + forwardtest/early.Tracker; IDX on daily bars with the engine's R formula
verdict: fail
tags: [backtest, forward-test, exits, limit-plans, idx, crypto]
source: claude
updated: 2026-12-10
---
# 2026-12-10 Forward bot early exits backtest

Method, rules and pass rules: `scripts/research/early_exits/PREREG.md` (written before any test read). What it means
and what changed: [[2026-12-10 Forward bot early exits]] (research note).

**Verdict: no rule passes.** One rule passed design (B1, a 3-day stale exit on swing plans) and failed its holdout.

Every rule closes at the next bar's open after a close of the setup's own bar, on top of the bot's exits today (stop,
target, `forward_bot.protect`). dR = rule minus baseline, R a fill. CI: 95%, 2,000 bootstrap draws over fill days.

## Crypto intraday limit plans, design (198,106 fills, 2020-01 → 2024-06)
Baseline: win 49.7% against a 55.3% break-even, -0.116R a fill. The walk equals round 10's `prot_r1` on every fill.

| Rule | Fired | dR 1x / 2x | CI | Fails |
|---|---|---|---|---|
| A1 thesis: close past the far edge | 21.3% | -0.0065 / -0.0083 | -0.0088 to -0.0041 | all |
| A2 thesis: close past the zone middle | 40.3% | -0.0126 / -0.0160 | -0.0165 to -0.0089 | all |
| B1 stale: 6 bars, under 0R | 9.0% | -0.0010 / -0.0018 | -0.0029 to +0.0008 | P1 P2 P3 |
| B2 stale: 12 bars, under +0.25R | 5.6% | +0.0004 / -0.0001 | -0.0012 to +0.0021 | P1 P2 P3 |
| C1 give-back: +0.5R then 0R | 20.2% | -0.0050 / -0.0072 | -0.0074 to -0.0024 | P1 to P4 |
| C2 give-back: +1R then +0.25R | 3.8% | -0.0001 / -0.0001 | -0.0003 to +0.0001 | P1 P2 P3 |
| E1 BTC flips under/over its 50-bar EMA | 9.6% | -0.0014 / -0.0022 | -0.0043 to +0.0013 | P1 to P4 |
| F1 fade: +1R then 2 closes against | 11.1% | -0.0014 / -0.0015 | -0.0026 to -0.0002 | P1 P2 P3 |
| F2 fade: +0.5R then 3 closes against | 10.5% | -0.0015 / -0.0023 | -0.0032 to +0.0001 | P1 P2 P3 |
| G1 funding: 0.1R paid and under 0R | 0.1% | -0.0001 / -0.0001 | -0.0002 to 0.0000 | P1 P2 P3 |

## Crypto swing limit plans, design (20,613 fills, 4,572 a year)
Baseline: win 53.1% against 51.4%, +0.035R a fill, total +716.4R, max drawdown 342.8R.

| Rule | Fired | dR 1x / 2x | CI | Win / break-even | Max DD (R) | Fails |
|---|---|---|---|---|---|---|
| A1 | 17.8% | +0.0027 / +0.0026 | -0.0048 to +0.0099 | 49.0 / 47.0 | 268.6 | P1 P2 P3 |
| A2 | 33.9% | +0.0071 / +0.0071 | -0.0058 to +0.0200 | 43.9 / 41.4 | 243.6 | P1 P2 P3 |
| **B1 stale: 3 days, under 0R** | 16.2% | **+0.0102 / +0.0103** | **+0.0020 to +0.0179** | 48.0 / 45.5 | 217.6 | **none** |
| B2 stale: 5 days, under +0.25R | 16.7% | +0.0119 / +0.0119 | +0.0026 to +0.0213 | 51.9 / 49.2 | 177.1 | P3 (3 of 5 years) |
| C1 | 16.8% | +0.0056 / +0.0058 | -0.0031 to +0.0139 | 47.1 / 44.8 | 237.3 | P1 P2 P3 |
| C2 | 4.0% | +0.0002 / +0.0001 | -0.0009 to +0.0012 | 53.1 / 51.4 | 336.2 | P1 P2 P3 |
| E1 | 9.1% | +0.0024 / +0.0020 | -0.0045 to +0.0090 | 52.5 / 50.5 | 326.9 | P1 P2 P3 |
| F1 | 16.5% | -0.0007 / -0.0013 | -0.0055 to +0.0042 | 53.1 / 51.4 | 289.2 | P1 P2 P3 |
| F2 | 14.3% | +0.0064 / +0.0062 | +0.0002 to +0.0126 | 52.3 / 50.1 | 206.0 | P1 P3 |
| G1 | 0.5% | +0.0009 / +0.0013 | -0.0002 to +0.0019 | 52.9 / 51.1 | 342.1 | P1 P2 P3 |

P3 is counted here with 2024's late fills (plans made before the cut, filled after it) inside 2024-H1, as declared. The
frozen verdict file counted them as a sixth year; merged, no rule's pass or fail changes (only A1 and A2 add P3).
B1 by side: longs +0.0115, shorts +0.0087. By year: 2020 -0.0025, 2021 +0.0096, 2022 +0.0224, 2023 +0.0090, 2024-H1
+0.0045. One rule passed, so there was no combination.

## Swing holdout, B1 only (14,377 fills, 2024-07 → 2026-11, one look)
dR +0.0024 at 1x, +0.0016 at 2x; CI -0.0110 to +0.0155 (t of day means -0.48); longs +0.0155, shorts -0.0125; 2024-H2
-0.0103, 2025 -0.0001, 2026 +0.0146. Fails H2 and H3. Baseline: win 51.7% against 50.3%, +0.029R, total +415.6R,
drawdown 286.9R; with B1: win 46.4% against 44.7%, +0.031R, +449.8R, 255.1R.

## IDX: 52w v10 and Alt v4 out-of-sample trades, design (235 trades, entries 2021-2024, 71 a year)
Baseline: win 35.7% against a 22.5% break-even, +0.514R a trade, total +120.7R, drawdown 19.1R. Recomputed R matched the
stored R within 0.02R on all 235.

| Rule | Fired | dR 1x / 2x | CI | Fails |
|---|---|---|---|---|
| B3 stale: 10 sessions, under 0R | 25.5% | -0.132 / -0.131 | -0.372 to +0.025 | all |
| B4 stale: 20 sessions, under +0.5R | 26.4% | +0.018 / +0.018 | -0.072 to +0.096 | P2 P3 |
| C3 give-back: +2R then +0.5R | 6.8% | -0.074 / -0.074 | -0.194 to +0.003 | P1 P2 P3 P4 |
| C4 give-back: +1R then 0R | 16.6% | +0.002 / +0.002 | -0.030 to +0.031 | P1 P2 |
| E2 IHSG flips under its 50-day EMA | 50.2% | -0.429 / -0.427 | -0.823 to -0.109 | all |
| F3 fade: +1R then 3 down closes | 40.9% | -0.282 / -0.281 | -0.525 to -0.055 | P1 P2 P3 P4 |

Nothing passed, so the 2025-2026 test trades were not read.

## The paper ledger, one look (scripts/research/early_exits/live_replay.py)
264 closed crypto trades and 13 open ones, replayed on Binance and Bybit klines; recomputed R matched the ledger within
0.01R on all 264. The bot's 190 intraday limit trades: win 45.8% against 42.9%, +0.073R, total +13.9R, drawdown 17.8R.

| Rule | Fired | dR a trade | CI | Total R | Drawdown |
|---|---|---|---|---|---|
| A1 | 38 | +0.032 | -0.012 to +0.057 | +20.0 | 15.9 |
| B2 | 18 | +0.031 | -0.032 to +0.086 | +19.8 | 15.9 |
| C1 | 45 | +0.083 | -0.028 to +0.185 | +29.6 | 10.5 |
| C2 | 18 | +0.068 | -0.007 to +0.129 | +26.9 | 11.0 |
| E1 | 14 | +0.038 | +0.001 to +0.085 | +21.2 | 16.0 |
| F1 | 35 | -0.015 | -0.108 to +0.084 | +11.1 | 11.6 |

The bot's 16 swing limit trades: B1 fired on none. Twelve December days in one market do not outweigh 198,106 history
fills on which C1 lost with its whole CI under 0; the bot's intraday plans are off since D-175 anyway.

Files: `data/results/research/early_exits/` (verdict_*_design.json, holdout_swing.json, verdict_idx_design.json,
live_summary.json, live_paths.json; per-coin parquet under intraday_design/, swing_design/, swing_holdout/).
