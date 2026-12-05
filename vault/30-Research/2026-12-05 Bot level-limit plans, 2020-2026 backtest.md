---
type: research
tags: [research, crypto, backtest, limit-plans, forward-bot]
source: claude
updated: 2026-12-05
---
# Bot level-limit plans, 2020-2026 backtest

Rassam, 2026-12-05, after [[2026-12-04 Crypto strategies round 7, new sources]]: **"Run it"**. This is a historical
backtest of the limit plans the forward bot places, from `screener/limits.py for_coin` (D-123, D-133). No strategy is
behind them, only a price level. One Sonnet agent ran it; I checked its numbers against its files. Decision: D-157.

## Verdict
- **Intraday limit plans lose in every year from 2020 to 2026.** That holds for both sides and both exit styles, and
  on every cut (all coins, coins with a perp). They lose before fees: -0.014R a fill (long) and -0.042R (short). Fees
  take another 0.08R a fill.
- **Swing limit plans show no level edge.** Longs win in up years and lose in down years. Shorts are the mirror image.
  That is the market's direction. On swing longs, a random limit at the same distance does as well as the level.
- **Waiting at a level beats a market entry at the next open,** because it saves costs. It does not make a profit.
- **No side, kind or exit style is supported.**

## Replay check (the live code path)
- **Plan rebuild:** 348 of 348 real placed plans were rebuilt exactly from `limits.for_coin`, fed the last 499 closed
  candles, as the live scan is. Limit, stop, target and level kind all matched.
- **What was rebuilt:** every plan in `data/portfolio/paper.json` whose spec starts with `limit:`, the bot's and
  Rassam's own Paper presses alike. 334 were intraday and 14 swing, on Binance and Bybit perp candles.
- **Engine check:** the agent's walk engine and the broker's own `_walk_order` and `_walk_position` were run on 8,000
  random paths: hold and protect, long and short. There were 0 mismatches in R, exit bar, exit reason or unfilled reason.

## Sample
- **Coins:** 571 coins that were ever in the point-in-time top 250, from 2020-01 to 2026-11-27. A coin counts only in
  the months it was a member.
- **Intraday:** plans read on closed 1h spot bars, every 24th hour per coin, at a per-coin offset so every hour of the
  day is covered. 707,093 plans: 354,664 long, 352,429 short.
- **Swing:** plans read on every closed daily bar and walked on 1h bars. 73,814 plans: 40,245 long, 33,569 short.
- **One plan per coin and side at a time.** The bot's ranking (best 15 per candle) and the picking agent could not be
  modelled, so every plan was measured.
- **Costs in R:** fees on entry and exit, the app's slippage tiers (2 bps BTC/ETH, 10 bps the rest), and real
  funding where the coin had a perp. Without a perp: spot fees (0.10%) and no funding.
- **Bars:**
  - 2,431 zero-volume 1h bars were dropped. There were no zero prices and no high-below-low bars.
  - Nine token swaps (COCOS x1000, LUNA, BNX, …) split their coin's series, so no plan crosses one. The first run had
    put a x1000 jump into one trade (+3,811R) before this fix.

## Results: every plan, all coins
R is net of costs. "Win %" is set against the break-even win rate. "Net %" is the unlevered price move per fill.

| Kind, side, exit | Plans | Fill % | R a plan (t) | R a fill | Win % / break-even | Net % a fill |
|---|---|---|---|---|---|---|
| Intraday long, hold | 354,664 | 46.0 | -0.045 (-7.8) | -0.097 | 34.2 / 37.3 | -0.12 |
| Intraday long, protect | same | 46.0 | -0.045 (-10.8) | -0.098 | 50.3 / 55.0 | -0.12 |
| Intraday short, hold | 352,429 | 46.6 | -0.057 (-9.7) | -0.121 | 33.3 / 37.3 | -0.20 |
| Intraday short, protect | same | 46.6 | -0.057 (-13.7) | -0.122 | 49.1 / 55.0 | -0.20 |
| Swing long, hold | 40,245 | 47.2 | +0.051 (3.4) | +0.108 | 28.8 / 26.0 | +1.23 |
| Swing long, protect | same | 47.2 | +0.017 (1.9) | +0.037 | 53.2 / 51.3 | +0.50 |
| Swing short, hold | 33,569 | 47.6 | +0.008 (0.5) | +0.017 | 26.3 / 25.8 | +0.38 |
| Swing short, protect | same | 47.6 | +0.013 (1.2) | +0.027 | 51.8 / 50.4 | +0.43 |

- **Exit styles:** "hold" keeps the plan's stop and 2R target. "Protect" is `config/screener.yaml forward_bot.protect`:
  a third off at +1R, break-even at +1R, +1R locked at +2R.
- **Coins with a perp at plan time** (the ones the bot can trade) have the same signs:
  - Intraday long: -0.056R a plan (hold), -0.050R (protect).
  - Intraday short: -0.032R (hold), -0.040R (protect).
  - Swing long: +0.014R (hold, t 0.8), 0.000R (protect).
  - Swing short: +0.041R (hold, t 2.2), +0.033R (protect, t 2.7).
- **t-stats** are clustered by the plan's UTC day.

## By year: R a plan, hold
| Kind, side | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | From 2024-07 |
|---|---|---|---|---|---|---|---|---|
| Intraday long | -0.023 | -0.002 | -0.041 | -0.049 | -0.060 | -0.064 | -0.060 | -0.060 (t -6.1) |
| Intraday short | -0.100 | -0.061 | -0.074 | -0.106 | -0.015 | -0.031 | -0.036 | -0.030 (t -3.3) |
| Swing long | +0.289 | +0.169 | -0.145 | +0.150 | +0.035 | -0.126 | -0.032 | -0.036 (t -1.2) |
| Swing short | -0.258 | -0.060 | +0.037 | -0.105 | +0.039 | +0.184 | +0.030 | +0.082 (t 3.0) |

- **Protect** gives the same signs every year. On intraday it never differs from hold by more than 0.015R.
- **Swing shorts:** the recent run (+0.082R from 2024-07) follows the 2025 alt-coin slide. The same shorts lost
  -0.258R in 2020 and -0.105R in 2023.

## Exit styles: protect minus hold
- **Intraday:** -0.0003R a plan (long, t -0.1) and -0.0005R (short, t -0.2). Protect neither helps nor hurts.
- **Swing long:** -0.034R (t -4.0). Protect hurts here.
- **Swing short:** +0.005R (t +0.6).
- **The forward trades disagree, and the sample is the reason.** They had protect costing -0.086R a trade (D-152),
  from only 153 trades. Over 700,000 plans the intraday difference is nil.
- **15m check:** re-walking 60 perps' plans on 15m perp bars moved R a plan by 0.004R or less.

## Controls
**1. Market entry at the next open,** with the same stop distance and target. It fills every plan and pays slippage.

| Kind, side | Market R a plan, hold / protect | Limit minus market, hold (t) |
|---|---|---|
| Intraday long | -0.196 / -0.207 | +0.151 (23.7) |
| Intraday short | -0.190 / -0.196 | +0.133 (16.6) |
| Swing long | +0.034 / -0.025 | +0.017 (0.75) |
| Swing short | -0.043 / -0.030 | +0.051 (2.0) |

**2. A limit away from any level,** 200 draws per plan. Each draw places a limit at a distance (in ATRs) drawn from the
real plans of that kind and side, outside every level zone `limits.levels` lists on that bar. Each draw keeps the plan's
own stop distance and target. Draws cover 10% of the intraday plans and every swing plan.

| Kind, side | Real R a plan | Random-limit R a plan | Difference (t) | Draws at or above real |
|---|---|---|---|---|
| Intraday long | -0.045 | -0.059 | +0.014 (3.0) | 0 of 200 |
| Intraday short | -0.059 | -0.066 | +0.007 (1.5) | 9 of 200 |
| Swing long | +0.051 | +0.056 | -0.005 (-0.6) | 166 of 200 |
| Swing short | +0.009 | -0.012 | +0.021 (2.2) | 0 of 200 |

On intraday the levels beat a random limit by a hair, and both lose. On swing longs the level does not matter.

## Demo account: 100,000 USDT, 1% risk, config/risk.yaml
- **Size:** the lower of 1% of equity at the stop and the 20% position cap, at 3x leverage, as `risk.plan` sizes.
- **Caps:** open risk 5% (pending orders count), daily loss 3%.
- **Drawdown pause:** a 15% drawdown pauses new orders for 30 days. The 30 days are the agent's choice; the yaml says
  "pause and review".

| Kind, side, exit | 2020 to 2026-11 (max drawdown) | Trades a year | From 2024-07 |
|---|---|---|---|
| Intraday long, hold | -98.1% (-98.8%) | 785 | -89.8% |
| Intraday short, hold | -99.6% (-99.7%) | 695 | -65.9% |
| Swing long, hold | +21.4% (-53.3%) | 69 | -10.8% |
| Swing long, protect | +9.0% (-54.2%) | 100 | -15.7% |
| Swing short, hold | -64.9% (-68.7%) | 61 | +36.3% (-17.1%) |
| Swing short, protect | -35.7% (-46.3%) | 90 | +8.8% |

Intraday with protect is -99.9% on both sides.

## Live so far
These are the `limit:` plans in `data/portfolio/paper.json`, from 2026-11-30 to 2026-12-04, read on 2026-12-05.
- **Bot and Rassam together:** 157 closed, 9 open, 173 unfilled, 21 pending. The fill rate is 49.0%, against 46-47% in
  history. R per closed fill is +0.044 ± 0.111 (one standard error).
- **The bot's own plans:** 145 closed, with R per closed fill -0.005 ± 0.113.
- **Against history:** history says -0.10 to -0.12 a fill on intraday. The live result sits about 1.4 standard errors
  above that, which is too few trades to tell the two apart.

## Limits of this measurement
- **Fills are optimistic.** A limit fills when the price touches it, as the paper broker fills. A live queue fills less,
  so real results are probably worse.
- **Plans were read on spot candles.** On 378 coin-and-bar pairs that gave a plan on both spot and perp candles, 79%
  had the same level kind. The median entry gap was 12.7 bps.
- **Slippage on memecoins** is above the app's 10 bps tier.
- **Swing covers one pass through bull and bear years,** so its sign says little about the next regime.
- **Not checked:** Bybit-only coins (the archive is Binance's), and a full rerun on perp candles.
- **No plan setting was tuned.** The perp subset, the 15m walk, the daily-bar walk and the gap-free subset are
  information only. Dropping plans with a missing bar moves intraday R a plan by 0.004 or less.

## Files
- **Code:** `scripts/research/crypto_round7/limits_hist/`: `engine.py`, `gen.py`, `ctrl.py`, `analyze.py`, `demo.py`,
  `validate.py`, `check_engine_vs_broker.py`, and the check scripts.
- **Results:** `data/results/research/crypto_round7/limits_hist/`.
  - `report.txt` and `summary.json` hold every table.
  - `demo_account.json` and `validate_live_replay.csv` sit beside them.
  - `work1_*` and `ctrl2_*` hold the raw per-plan data.
- **Rerun:** `run_pass1.sh` then `run_post.sh` (about 2 hours).

Related: [[2026-12-03 Sniper limit entries and the bot guard]], [[Strategy Grades]].
