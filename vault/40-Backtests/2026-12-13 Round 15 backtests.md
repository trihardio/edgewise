---
type: backtest
date: 2026-12-13
market: [crypto, idx, us]
status: done
verdict: no new rule passes the paper-route rule; the delisting short's bot entry fixed; the forced-flow book measured
tags: [backtest, crypto, idx, us, round-15, low-timeframe, monte-carlo]
source: claude
updated: 2026-12-13
---
# Round 15 backtests (2026-12-13)

Narrative and decisions: [[2026-12-13 Strategies round 15]] (D-195, D-196). Every table below is copied from the
workstream files under `scripts/research/round15/` (w1-w5 `report.md`, `changes.md`, `out/`; `lead_book/out/book.json`).
Costs: perp taker 0.05% a side, slippage 2 bps majors / 10 bps alts, real funding; IDX lots, ticks, 1 tick slippage;
every result also at 2x costs. Crypto low-timeframe split: design before 2023-01-01, validation 2023-01-01 on.

## Finalists and the paper-route verdict
| Rule | Design: trades, mean R 1x [2x], PF | Validation: trades, mean R 1x [2x], PF | Why it fails | Versions tried |
|---|---|---|---|---|
| W1 V30: BTC/ETH OI-confirmed 6h break, long, bear/mixed | 204, +0.225 [+0.131], 1.55 | 328, -0.007 [-0.159], 0.99 | below costs; ETH -0.050R; -0.143R without best 10 days | 30 |
| W1 V23: same, 0.75 ATR stop | 224, +0.198 [+0.016], 1.33 | 367, -0.026 [-0.306], 0.96 | negative | 30 |
| W2 V33: long alts lagging a 4-sigma BTC 15m impulse, fast bear, limit | 543 orders (47% filled), +0.310 [+0.264], 3.27 | 294 orders (76% filled), +0.161 [+0.056], 1.34 | 2025-03-02 gave 66R of 47R; -0.448R without best 10 days; 2026 -0.175R | 34 |
| W4 Crash Rebound v2, bull off | +0.360 | 351, +0.466 | fails the shift control in design; -0.45R without best 3 coins and 10 days | 36 |
| W5 IDX Sweep Reclaim v3, mixed label only | 16 trades on 3 days (2020-23 hourly) | 33, +0.517 [+0.284], 2.17; p5 -0.179 | too few design days; two rebounds | 24 |
| W5 Gap Drift, 40-bar hold | 220, +0.377 [+0.368], 1.57 | 229, +0.870 [+0.863], 2.40 | random entries gain +0.19R from the same hold (basket drift) | 24 |

## Monte Carlo (5,000 day-clustered draws)
| Rule | Mean R 5 / 50 / 95% | Max drawdown at 1% risk 5 / 50 / 95% | P(-5R before +5R) |
|---|---|---|---|
| W1 V30 design | +0.069 / +0.225 / +0.377 | -16.9 / -9.6 / -5.8% | 0.19 |
| W1 V30 validation | -0.123 / -0.007 / +0.110 | -40.0 / -23.3 / -12.4% | 0.52 |
| W2 V33 validation | -0.22 / . / +0.47 | . | 0.43 |
| W5 Sweep Reclaim validation | -0.178 / +0.466 / +1.234 | -10.9 / -5.5 / -2.7% | 0.20 |
| W5 Gap Drift 40 validation | +0.494 / +0.862 / +1.263 | -20.6 / -12.6 / -8.3% | 0.23 |

## Demo accounts (100,000 USDT or Rp 100 m, risk.yaml limits)
| Rule | Window | 0.25% risk | 1% risk | 1% risk at 2x costs |
|---|---|---|---|---|
| W1 V30 | validation | -0.7% (DD -3.8%) | -4.8% (DD -14.4%) | -41.5% (DD -41.7%) |
| W2 V33 | validation | +7.6% (2x +1.0%) | +2.4% | -14.5% (DD -27.6%) |
| W5 Sweep Reclaim alone | app window 2024-12..2026-11 | . | +9.0% (DD -4.3%) vs +11.3% unchanged | +5.4% vs -15.4% unchanged |
| W5 Gap Drift 40 | 2018-2026 | . | +229.8% (DD -9.4%) vs +102.4% unchanged | +227.1% |

## Delisting Notice Short entry latency (exits frozen; validation 2023-26, 142 trades, 55 days)
| Entry | L1 | L2 | L5 | L15 | L30 | L60 | Tested hourly entry | Bot's next check (before D-195) |
|---|---|---|---|---|---|---|---|---|
| R 1x | +1.37 | +1.09 | +0.60 | +0.67 | +0.95 | +0.82 | +0.86 | +0.50 |
| R 2x | +1.11 | +0.85 | +0.35 | +0.41 | +0.67 | +0.56 | +0.59 | +0.22 |

## The forced-flow book (Claude's own strategy, [[Crypto Forced-Flow Book]])
Listing Decay Short 1% + Delisting Notice Short 0.25% (tested entry) + V36 condor (max loss 0.25%), 2024-07-01 to
2026-10-31, each part out of sample. Compounded at exits; Monte Carlo 5,000 draws of calendar weeks.

| Book | Trades | Total | Max DD | MC total 5 / 50 / 95% | MC max DD 5 / 50 / 95% | P(loss) |
|---|---|---|---|---|---|---|
| 5% open-risk cap, 1x | 308 of 468 | +45.4% | -8.7% | +7.3 / +45.2 / +95.8% | -18.1 / -9.7 / -5.6% | 2.1% |
| 5% cap, 2x | 308 of 468 | +26.2% | -10.6% | -7.1 / +26.1 / +70.6% | -22.8 / -12.0 / -6.7% | 10.5% |
| no cap, 1x | 468 | +105.2% | -10.5% | +32.7 / +104.7 / +220.0% | -20.5 / -11.5 / -7.1% | 0.5% |
| no cap, 2x | 468 | +63.1% | -14.4% | +6.4 / +62.4 / +152.0% | -24.8 / -13.7 / -8.2% | 2.9% |

Capped by part (1x): delisting short 97 trades +0.806R (+21.0%), listing short 121 trades +0.135R (+17.0%), V36 90
trades +0.118R (+2.7%). By year: 2024 H2 +1.9%, 2025 +15.3%, 2026 to October +23.7%. Capped totals over 50 same-time
entry orders: +30.6% to +53.8% (median +45.2%). V36 has no 2x column; its 1x R is used at 2x.

## Families with no finalist (design only, validation unread unless stated)
W1: OI flush rebound (-0.16 to -0.29R), taker absorption (-0.05 to -0.41R), covering-break fade (-0.06 to -0.16R),
volatility gate (open 94-99% of design). W2: volume shock (-0.11 to -0.15R), hourly dispersion (-0.04 to -0.10R). W3:
perp launch for spot coins (<= +0.03R, 98 trades), Upbit KRW listing long (-0.63R, 133), first Monitoring Tag short
(+0.39R but -0.60R without best 10 days). W4: ICT Sweep v2-v5 (122,052 trades, design -0.098R, validation -0.142R),
Donchian and Squeeze gates (no-ops), swing limit plans with shorts off (+30.8 pp design, -43.4 pp validation). W5: five
hourly IDX rules have no positive regime cell on 2020-23; Prior-Day High Break and VWAP Reclaim mixed-only fail the app
window; Rp 1/2/10 bn liquidity floors lose to the tested Rp 5 bn book on design.
