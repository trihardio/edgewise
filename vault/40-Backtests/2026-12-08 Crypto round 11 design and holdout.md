---
type: backtest
date: 2026-12-08
market: crypto
status: done
verdict: no version passed
tags: [backtest, crypto, round-11]
source: claude
updated: 2026-12-08
---

# Crypto round 11: design results and the four holdout looks (2026-12-08)

Tables for [[2026-12-08 Crypto strategies round 11]] (D-177). Protocol: `scripts/research/crypto_round11/PROTOCOL.md`.
Design = before 2024-07-01. Holdout = 2024-07-01 to 2026-10-31. Costs: fee 0.05% a side; slippage 2 bps BTC and ETH,
10 bps other coins, 30 bps for an entry within an hour of a notice; real funding with its sign; 2x doubles fees,
slippage and funding paid. Short legs of a basket are liquidated at +100% from the rebalance price. Gates: trade rules
need 100 trades on 40 days, +0.15R at 1x and above 0 at 2x, profit factor 1.3, day-clustered t 2.5, above 0 without
the best 5 days and the best 10 coins, and a margin over a control at t 2.0; baskets need Sharpe 1.0 at 1x and 0.5 at
2x, drawdown within 25%, Sharpe 0.5 without the ten best coins, 60% of years positive. Each family's `predeclared.md`
was hashed before any return was computed (`looks.json`).

Holdout looks taken: 4 (Korean L4, baskets A1 and A2, positioning H1R). All failed.

## 1. Korean exchange notices: short the Binance perp after an Upbit notice
| ver | rule | trades/days | avg 1x | avg 2x | win% (break-even) | day t | verdict |
|---|---|---|---|---|---|---|---|
| L1 | KRW listing, first bar, 24h, 2 ATR stop | 33/26 | -0.67R | -0.94R | 18 (39) | -2.98 | fail |
| L2 | same, 72h | 33/26 | -0.30R | -0.57R | 18 (24) | -0.26 | fail |
| L3 | same, 7 days | 33/26 | -0.39R | -0.67R | 15 (22) | -0.46 | fail |
| L4 | KRW listing, first bar, 7 days, no stop | 33/26 | +6.76% | +4.93% | 82 (60) | 2.04 | fail (count) |
| L5 | same, 24h, no stop | 33/26 | +4.24% | +2.56% | 76 (54) | 1.21 | fail |
| L6 | entry +3h, 7 days, no stop | 33/26 | +7.97% | +6.92% | 85 (53) | 3.19 | fail (count, days) |
| L7 | entry +24h, 7 days, no stop | 33/26 | +1.72% | +1.26% | 58 (51) | 0.93 | fail |
| L8 | non-KRW market listing, 7 days, no stop | 24/18 | +8.85% | +7.88% | 71 (40) | 2.18 | fail |
| C1 | caution designation, 72h, 2 ATR stop | 7/7 | +1.16R | +0.54R | 71 (37) | 1.29 | fail (count) |
| C2 | caution designation, 7 days, no stop | 7/7 | +22.3% | +20.5% | 86 | 1.67 | fail (count) |
| D1 | end of support, 72h, 2 ATR stop | 4/4 | +0.13R | -0.20R | 50 (45) | 0.14 | fail |

**Holdout look, L4** (declared replication look; `frozen-L4.json`): 112 trades, 105 days, 111 coins. +2.34% at 1x,
-5.08% at 2x, median +9.83%; win 73% (break-even 69%); profit factor 1.22; day t 0.78; -1.62% without the ten best
coins; margin over volume-matched coins +1.83% (t 0.62). Fails 2x costs, profit factor, t, the coins cut and the
control. By year at 1x / 2x: 2024 H2 +0.38 / -1.79%, 2025 +0.84 / -7.45%, 2026 +4.60 / -3.14%. Gross median +14.7%,
80% gross winners; funding -6.6% of position a trade (77% paid); 6 liquidations. Worst trade -137% (capped at -100%
the averages are +2.88% and -3.07%). Tradable events a year: 2023 10, 2024 21, 2025 54, 2026 to October 46.

## 2. Listing structure: filters and exits on Crypto Listing Decay Short (design only)
| id | version | trades | avg R 1x / 2x | win % (break-even) | day t | total R/yr vs parent | paired diff, t | verdict |
|---|---|---|---|---|---|---|---|---|
| V01 | parent | 182 | +0.223 / +0.183 | 60.4 (49.3) | 2.76 | +9.03 | – | reproduces |
| V02 | day-0 front-loading, top 60% | 103 | +0.251 / +0.227 | 61.2 (49.0) | 2.34 | -3.27 | +0.065, t 0.41 | fail |
| V03 | airdrop listings only | 46 | +0.227 / +0.214 | 60.9 (49.4) | 1.85 | -6.71 | +0.005, t 0.03 | fail |
| V04 | primary listings only | 112 | +0.134 / +0.109 | 56.2 (49.5) | 1.25 | -5.70 | -0.233, t -1.46 | fail |
| V05 | float < 20% (72 covered) | 37 | +0.067 / +0.046 | 54.1 (50.7) | 0.44 | -8.48 | -0.421, t -1.66 | fail |
| V06 | FDV ≥ $1B (72 covered) | 57 | +0.325 / +0.306 | 63.2 (47.7) | 2.29 | -4.92 | +0.255, t 0.80 | fail |
| V07 | funding guard, 0.274%/24h | 194 | +0.181 / +0.157 | 58.2 (48.5) | 2.65 | -1.21 | -0.056, t -1.07 | fail |
| V08 | no management, 5-day stop, 60d | 143 | +0.205 / +0.149 | 35.7 (29.3) | 0.92 | -2.52 | -0.116, t -0.72 | fail |
| V09 | no management, 10-day stop, 60d | 110 | +0.200 / +0.144 | 48.2 (39.5) | 1.10 | -4.14 | -0.190, t -1.33 | fail |
| V10 | V09 with 90d time stop | 110 | +0.171 / +0.119 | 43.6 (36.8) | 0.84 | -4.85 | -0.223, t -1.46 | fail |

No holdout look. Leak check: the parent given one future bar scores +0.458R against +0.223R. The parent in the spent
window, for the anatomy only: 234 trades, 138 coins, +0.204R, 2x +0.145R, 61.5% wins (50.7%), profit factor 1.56, day t
2.45, 100 trades a year. Dropped before any number: ages 1 to 9 (round 7 ran 7,877 short versions there) and Bybit
(round 8: +0.038R).

## 3. Positioning: open interest and long/short ratios
| version | sample | Sharpe 1x / 2x | t | leg win % (break-even) | verdict |
|---|---|---|---|---|---|
| H1a top-trader accounts, weekly, continuation | 77 weeks, 2023-01 to 2024-06 | -2.31 / -3.47 | -2.81 | 48.8 (52.8) | fail |
| H1b same, daily | 546 days | -3.26 / -5.41 | -3.99 | 51.1 (53.5) | fail |
| H1c top-trader positions, weekly | 77 weeks | -2.18 / -3.82 | -2.65 | 50.3 (52.9) | fail |
| H1d same, daily | 546 days | -2.29 / -4.80 | -2.81 | 50.1 (51.4) | fail |
| H1R published form, daily deciles | 546 days | 0.18 / -1.28 | 0.22 | 48.9 (48.8) | fail |
| H2a retail contrarian, Binance | 133 weeks, 2021-12 on | 0.92 / 0.27 | 1.48 | 50.5 (48.8) | fail |
| H2b retail contrarian, Bybit | 148 weeks, 2021-08 on | 1.10 / 0.39 | 1.85 | 49.7 (48.1) | fail (2x, coins) |
| H3a open interest crowding composite | 133 weeks | -0.78 / -1.92 | -1.25 | 49.6 (50.8) | fail |
| H3b flush event, long, stop and target | 1,841 trades, 444 days | -0.025R / -0.043R | -1.16 | 46.2 (48.8) | fail |
| H4 top traders minus retail | 77 weeks | -0.49 / -1.74 | -0.60 | 48.9 (49.6) | fail |

Without the ten best coins: H2b -0.08, H2a -0.02. Single legs of H2b: long 0.05, short 0.49, drawdowns -85% and -76%.

**Holdout look, H1R** (declared replication look; `frozen-H1R-replication.json`): 853 daily rebalances. Sharpe 0.43 at
1x, -0.20 at 2x; t 0.66; drawdown -43.9%; -1.82 without the ten best coins. +25.2% at 1x = price -27.7%, funding
+130.6%, costs -56.2%. By year: 2024 +24.9%, 2025 +10.9%, 2026 -9.6%. Fails Sharpe, 2x, drawdown, coins and t.

## 4. Baskets
**A. Round 10's weekly funding tilt, replication looks** (`frozen-A1.json`, `frozen-A2.json`; 122 Mondays).

| | A1 = 7-day tilt, top 30 | A2 = 3-day tilt + 1-week momentum, equal risk |
|---|---|---|
| Design with liquidation, Sharpe 1x / 2x | 0.96 / 0.35 | 1.29 / 0.65 |
| Holdout Sharpe 1x / 2x | 0.65 / 0.22 | 1.26 / 0.91 |
| t (weekly) | 0.99 | 1.93 |
| Total 1x / 2x | +52.1% / +3.4% | +173.8% / +97.3% |
| By year 1x: 2024 H2 / 2025 / 2026 | +46.9 / +8.1 / -4.2% | +23.9 / +66.3 / +32.9% |
| Maximum drawdown / worst week | -42.2% / -9.5% | -21.9% / -9.4% |
| Without the ten best coins, Sharpe 1x / 2x | -0.64 / -1.15 | -0.75 / -1.34 |
| Without them, by year 1x | +35.6 / -33.0 / -36.5% | +4.1 / -21.9 / -21.7% |
| Funding share of gross | 1.28 | 0.64 |
| Liquidations 2024 / 2025 / 2026 | 3 / 8 / 14 | 2 / 4 / 13 |
| Checks failed | Sharpe 1x and 2x, drawdown, coins, t | coins, t |

Round 10's design numbers reproduce exactly (1.0944 / 0.4909 and 1.3523 / 0.6982 without liquidation).

**B. Dilution book** (design 2020-02 to 2024-06, 230 weeks; no holdout look).

| Version | Sharpe 1x / 2x | t | Total | Max DD | Without 10 best | Without the liquidation cap | 2021 | Verdict |
|---|---|---|---|---|---|---|---|---|
| B1-W long BTC, short top-50 alts, weekly | -0.19 / -0.68 | -0.41 | -33.6% | -64.1% | -0.30 | -0.20 | -62.3% | fail |
| B1-M monthly | -0.08 / -0.55 | -0.18 | -24.3% | -58.7% | -0.28 | -0.27 | -57.1% | fail |
| B2-W beta neutral, weekly | -0.24 / -0.70 | -0.50 | -37.5% | -66.5% | -0.32 | -0.25 | -63.7% | fail |
| B2-M monthly | -0.02 / -0.46 | -0.04 | -18.9% | -64.3% | -0.22 | -0.15 | -58.4% | fail |
| B3-W long old alts, short young alts, weekly | 0.13 / -0.49 | 0.28 | +2.0% | -38.2% | -0.28 | 0.08 | -20.6% | fail |
| B3-M monthly | 0.45 / -0.11 | 0.94 | +43.9% | -36.1% | -0.01 | -0.21 | -20.3% | fail |
| B4-W long BTC, short young alts, weekly | 0.12 / -0.22 | 0.26 | -6.5% | -69.3% | -0.09 | 0.09 | -64.8% | fail |
| B4-M monthly | 0.30 / -0.06 | 0.63 | +21.7% | -68.2% | 0.13 | -0.28 | -66.5% | fail |
| B5 B3-M with a volatility target | 0.69 / 0.22 | 1.45 | +51.2% | -23.2% | 0.23 | -0.03 | -12.8% | fail |
| B6 B3-M with a squeeze guard | -0.06 / -0.36 | -0.13 | -8.1% | -32.1% | -0.63 | -0.63 | -26.1% | fail |

Young cohort against random alts on the same dates: B4-W at the 99.5th percentile of 200 random cohorts, B4-M 97.5th.
BTC perp long alone over the same window: Sharpe 0.77, +247%, drawdown -79%.

## 5. Size and book (trades from windows already read; no look)
Listing Decay Short, holdout 239 trades, protocol costs with real funding: +0.1885R (2x +0.1222R), 60.3% wins, day t
2.33 (engine costs: +0.2010R, 61.5%, t 2.51). Account at 100,000, compounding, every open trade marked daily:

| Risk a trade | Yearly / max drawdown (the actual path) | Block Monte Carlo: yearly median / drawdown 95th | Edge halved: yearly / drawdown 95th / chance of -25% drawdown |
|---|---|---|---|
| 1.0% | +19.3% / -14.1% | +19.3% / 17.5% | +9.2% / 23.6% / 3.5% |
| 1.5% | +27.6% / -19.8% | +28.2% / 25.5% | +12.5% / 33.9% / 21.9% |

Delisting Notice Short, holdout 182 trades (+0.5305R, 30.8% wins): 0.5% gives +25.6% / -16.5% on the path, halved-edge
drawdown 30.1%; 0.25% gives +12.5% / -8.6% and 16.3%. Book, 2025-01 to 2026-10: bot sizes today (1% and 0.5%) +50.6% /
-18.4% on the path, halved-edge drawdown 36.1%; 1% and 0.25%: +35.3% / -15.0% and 28.1%. Correlation of the two rules:
daily 0.116, weekly 0.036. Full Kelly on the listing holdout: 18.3% (bootstrap 7.82% to 28.63%).

The demo figure +27.85% / -5.6% reproduces exactly with the app's `batch.demo_account`: 159 trades taken, 80 skipped
by the 5% open-risk limit and the crypto bucket, equity booked at exits. The same function without the two limits:
+52.52% / -12.3%.

## The checker's re-derivations
| Claim | Tester | Checker |
|---|---|---|
| Listing short at 1%, daily marks | +52.9%, -14.06%, 20 open, 19.23% open risk | identical with one position a coin (238 of 239 taken); all 239: +51.24%, -15.02% |
| Drawdown 95th, 1% / 1% halved / 1.5% halved | 17.5% / 23.6% / 33.9% | 17.7% / 23.7% / 33.9% (entry weeks only: 26.7% at 1% halved) |
| Korean L4, 25 trades recomputed | funding and net per trade | gross 25 of 25 equal; funding within 0.21 points; 22 random trades -3.44% against -3.46% |
| ALPACA "+55% of equity in a week" | as worded | does not hold: 6.70 times in two days, a 5% long adds about +27.8% |
