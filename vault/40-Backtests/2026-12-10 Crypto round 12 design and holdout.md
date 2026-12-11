---
type: backtest
date: 2026-12-10
market: crypto
status: done
verdict: no version passed
tags: [backtest, crypto, round-12, meta-labeling, limit-plans, delisting]
source: claude
updated: 2026-12-10
---

# Crypto round 12: design results and the three holdout looks (2026-12-10)

Tables for [[2026-12-10 Crypto strategies round 12]]. Rules frozen before any test read:
`scripts/research/crypto_round12/PREREG.md`. Costs: fee 0.05% a side (perps), slippage 2 bps BTC and ETH, 10 bps other
coins, 30 bps on notice entries; real funding with its sign; 2x doubles fees, slippage and funding paid. With four
possible looks the day-clustered t bar is 2.5.

Holdout looks taken: 2 (F1 long side; F3 one pass over Bybit and OKX notices). F2 failed design, so its two looks were
not taken. All failed.

## F1. Meta-labeling the bot's intraday level-limit plans
Plans: D-157's 707,093 stored intraday plans (327,597 fills), with round 10's chart checks from the live
`hunt.confirmations`. Exit: the bot's protect rule. Model: logistic regression per side on 23 facts known when the plan
is made (level type, six checks, stop and limit distance in ATRs, ATR %, stop %, perp, hour, BTC regime, breadth, coin
and BTC returns over 24 h and 168 h, coin volume); M2 adds every fact times the three regime facts. Train 2020-01 to
2022-12, validation 2023-01 to 2024-06. Source: `data/results/research/crypto_round12/meta_validation.json`,
`meta_holdout.json`.

| Side, version | Validation fills | R a fill 1x / 2x | Win % (break-even) | Day t | Random same days |
|---|---|---|---|---|---|
| Long, every plan | 40,035 | -0.119 / -0.271 | 50.2 (55.9) | -6.68 | |
| Long, M1 top 10% | 1,112 | +0.063 / -0.019 | 54.8 (51.8) | 1.20 | -0.054 |
| Long, M2 top 5% | 725 | +0.088 / +0.005 | 56.1 (51.9) | 1.25 | -0.038 |
| **Long, M2 top 10% (chosen)** | 1,579 | +0.069 / -0.018 | 54.7 (51.4) | 1.21 | -0.054 |
| Long, M2 top 20% | 3,395 | +0.002 / -0.091 | 52.7 (52.6) | 0.04 | -0.075 |
| Short, every plan | 38,581 | -0.155 / -0.305 | 49.0 (56.5) | -8.65 | |
| Short, best (M2 top 5%) | 2,325 | -0.082 / -0.202 | 52.0 (56.0) | -1.74 | -0.124 |

Shorts stopped at validation (best below +0.05R): no holdout look. Longs passed the validation stop rule.

**Holdout look, long M2 top 10%, 2024-07-01 to 2026-11-27** (refit on 2020-01 to 2024-06):

| Measure | Value | Pass rule | |
|---|---|---|---|
| Fills (a year) | 3,614 (1,500) | 100 | met |
| R a fill, 1x / 2x | -0.025 / -0.101 | +0.15 and above 0 | **failed** |
| Win % (break-even) | 51.5 (52.8) | | |
| Profit factor | 0.95 | 1.3 | **failed** |
| Day-clustered t | -0.82 on 688 days | 2.5 | **failed** |
| Random pick, same days and side | -0.114, 0 of 1,000 draws at or above | p < 0.05 | met |
| 2024-H2 / 2025 / 2026 | +0.186 / -0.025 / -0.083 | all above 0 | **failed** |
| Holdout / validation | -0.37 | 0.5 | **failed** |

The model ranks plans better than chance (+0.09R a fill over a random pick of the same days), but the pool it picks
from loses about 0.11R a fill, so the best tenth still loses. Demo and Monte Carlo were not run: earlier gates failed.

## F2. Learned cross-sectional ranker, weekly perps (design only)
Ridge on twelve ranked features (7, 28 and 84-day returns, 28-day volatility and largest day, 7-day funding, volume
ratio, listing age, beta, residual return, distance from the 90-day high, illiquidity), refitted every 13 weeks,
walk-forward 2022-01-03 to 2024-06-24 (129 weeks). Source: `data/results/research/crypto_round12/xrank/design.json`.

| Version | Sharpe 1x / 2x | Total | Max drawdown | Without 10 best coins | Years | Liquidations | Verdict |
|---|---|---|---|---|---|---|---|
| X1 market neutral, 10 long / 10 short | -0.66 / -1.36 | -42.6% | -56.4% | -1.43 | 2022 -5.7%, 2023 -23.6%, 2024 H1 -20.4% | 12 | fail |
| X2 regime-conditional (up 32 weeks long-only, down 55 short-only, mixed 42 neutral) | 0.07 / -0.30 | -43.6% | -83.4% | -0.17 | 2022 +74.0%, 2023 -56.2%, 2024 H1 -26.1% | 8 | fail |

X1: price -20.0%, funding -3.0%, costs -22.0% of equity summed over the coins; legs win 51.0% against 52.7% break-even.
The ranks are right more often than not (in-sample rank correlation 0.11 with the last fit), but the short leg holds
young, volatile coins and the squeezes (12 liquidations) cost more than the ranks earn. No holdout look.

## F3. The frozen delisting short on Bybit and OKX notices (one look)
Notices from the public APIs: Bybit 515 (2022-08-11 to 2026-12-09), OKX 146 (2024-01-05 to 2026-12-09); 397 and 90 kept
as coin delistings. Leg (a) shorts the Binance perp of the same coin. Independent = no Binance delisting or
Monitoring Tag notice within 7 days. Source: `data/results/research/crypto_round12/delist_venues/report.json` and
`trades_leg_a.csv` (figures below recomputed by the lead of this round from the trade file).

| Leg | Trades / days | Avg R 1x / 2x | Win % (break-even) | PF | Day t | Without best 5 days | Verdict |
|---|---|---|---|---|---|---|---|
| (a) independent | 159 / 85 | +0.41 / +0.16 | 35.8 (26.8) | 1.53 | 1.47 | -0.10 | **fail** (t, best days) |
| (a) with a Binance notice near | 24 | +0.47 / +0.31 | | 1.91 | 1.03 | | not judged |
| (b) Bybit's own perp | 303 / 149 | +0.07 / -0.27 | 32 (31) | 1.08 | 0.76 | -0.09 | no rule; flat |

By year, independent: 2024 15 trades +0.45R, 2025 90 trades +0.80R, 2026 53 trades -0.25R. By venue: Bybit notices
74 trades +0.06R, OKX 85 trades +0.72R. OKX serves no bars for 127 of 128 delisted swaps, so leg (b) is Bybit only.
The tester's own "without the best 5 days" read +0.10R (a different day ranking); recomputed by day sums it is -0.10R.
The tester added a "technical delisting" text filter after a first run; the first run (164 trades, +0.42R, t 1.50)
fails the same way.

## Descriptive reads (no gate)
Paper ledger replays, the selection test and the ICT comparison are in the research note. Sources:
`reconcile.json`, `selection.json`, `forensics.json`, `ict.json` in `data/results/research/crypto_round12/`.
