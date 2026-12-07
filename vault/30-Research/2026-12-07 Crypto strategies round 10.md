---
type: research
date: 2026-12-07
markets: [crypto]
status: done
tags: [research, round-10, crypto, delisting, limit-plans, funding, momentum, exits, forward-test]
source: claude
updated: 2026-12-07
---

# Crypto strategies round 10 (2026-12-06 to 2026-12-07)

Rassam, 2026-12-06: "im still very disappointed in the forward testing results of the strategies. i want you to
rethink and restrategize everything, create new strategies that actually work in the crypto market ... improve ALL of
the current strategies on crypto ... achieve a higher WR, high profit. the forward test bot can also early close
positions ... experiment with everything, smaller/bigger SL, smaller/bigger TP". Decisions: D-173 (the delisting short
in the forward test) and D-174 (this round).

**Result in one line:** four families, 164 pre-declared versions, none passed its design gate. One came close on an
unread window ([[Crypto Delisting Notice Short]]) and is in the paper forward test at Rassam's ask. The bot's limit
plans, 173 of its 193 closed trades, lose on history in every cell tested.

## How it ran
- Three Sonnet scouts first: a ledger of everything rounds 1 to 9 tested (no window up to 2026-11-27 is unread by
  every round; every exit idea had been run), a map of the cached data and the harness, and a web search for published
  crypto effects from 2022 to 2026.
- Four Opus testers under one written protocol: design rows only, a frozen file before any holdout look, one look,
  real funding with its sign, results at 1x and 2x costs, day-clustered t, random-entry controls, a leak check that the
  honest version scores below a version given future data.
- Code: `scripts/research/crypto_round10/<family>/`. Results: `data/results/research/crypto_round10/<family>/`.

## What the paper ledger showed first (244 closed crypto trades, 2026-11-28 to 2026-12-06)
| Group | Trades | Win % | Sum R |
|---|---|---|---|
| Bot, intraday limit long | 99 | 34 | -19.0 |
| Bot, intraday limit short | 71 | 56 | +27.2 |
| Bot, ICT sweep market orders | 19 | 11 | -13.8 |

All 100 limit longs were opened while the crypto brief read alts as bear. Shorts at an order block: 31 trades, 74%
wins, +0.96R. Shorts with 6 of 6 chart checks: 41 trades, 68% wins, +0.70R. A stop closes at -1.1R to -1.2R and a
target pays 1.6R to 1.9R after costs and the one-third exit, so the break-even win rate is about 39%. 46 of 98 losers
were at +0.5R or better first. These became the limit-plan hypotheses below; one falling week proves nothing.

## 1. Event shorts: Monitoring Tag and delisting notices (18 versions)
Binance's own announcements, exact to the minute; 59 tradable events on 28 days before 2025. Costs 0.05% fee and 30 bps
slippage a side.

| Version | Trades / days | Avg | Day t |
|---|---|---|---|
| Pooled, 72 h, 2 ATR stop (closest) | 59 / 28 | +1.00R (2x +0.67R) | 2.17 |
| Same trades, no stop | 59 / 28 | +0.30% of position | -0.09 |
| Perp delisting, 24 h, no stop | 36 / 19 | -5.46% | -1.10 |

No version passed (gate t 2.5; the closest earns +0.02R without its best 5 days). The lead spent the one holdout look
on the closest version anyway, reason and pass rule frozen first: the design sample cannot grow and the window was
unread.

| Holdout 2025-01 to 2026-10 | Value | Pass rule |
|---|---|---|
| Trades / days | 182 / 59 | 100 / 40, met |
| Avg R (2x costs) | +0.53 (+0.29) | +0.15 and above 0, met |
| Win % (break-even) | 30.8 (21.5) | |
| Profit factor | 1.63 | 1.3, met |
| Margin over volume-matched coins, same day | +0.75R, t 2.67 | t 2.0, met |
| Without the best 5 days | +0.13R | above 0, met |
| Day-clustered t | 1.83 | 2.5, **failed** |

By type (made after the look): tags 76 trades -0.00R; perp delisting 51 trades +0.99R; spot and perp in one notice 44
trades +0.69R; spot only 11 trades +1.45R. 2025 +0.73R, 2026 +0.39R. Speed: a spot delisting notice falls 14.9% in
its first minute; tags and perp-only notices leave about 1 to 1.3 points in minutes 1 to 15. Of the preprint's "-9.6%
next day" a perp short kept +1.7% on average and nothing at the median (16 tagged perps). A no-stop short can lose
more than its margin (ANC, 2022-05-13: -112%). The research filter missed two notices whose contracts end in "BUSDT".

## 2. The bot's level-limit plans, conditioned and with early closes (109 versions)
D-157's stored plans re-walked (429,764 intraday and 45,057 swing design plans, 2020-01 to 2024-06; fills and R equal
D-157's exactly).

| Group | Fills | R a fill (1x / 2x) | Verdict |
|---|---|---|---|
| Intraday long, 21 cells | 98,937 plain | -0.085 / -0.221; best cell -0.000 on 409 fills | fail |
| Intraday short, 21 cells | 99,169 plain | -0.147 / -0.280; one cell +0.005 on 118 fills | fail |
| Swing long, breadth above 60% | 5,327 | +0.196 / +0.155, win 60% vs 50.5% break-even, t 5.6 | fails the control |
| Swing short, 21 cells | 9,261 plain | -0.028 / -0.042 | fail |
| Exits B1 to B4, intraday | | long best -0.079, short best -0.133 | fail |

- Cells: BTC above or below its 200-day average and 50-day EMA; breadth of the point-in-time top 100 above their
  50-day EMA; level type (order block, support/resistance, fair value gap); 6 of 6 chart checks; their combinations.
- Exits: full exit at +1R; close when not at +0.5R four bars after the fill; close on a 1h close past the level;
  stop to entry after +0.5R. None beats the bot's current exits by enough to matter, and none is positive intraday.
- The swing-long gain is market direction: a random limit on the same bar does as well or better (real minus random
  -0.019R a plan), and the cells fell to about 0 after 2024-07.
- The December pattern on history: intraday shorts with the BTC bear gate made -0.16R in 2022, -0.07R in 2025 and
  -0.08R in 2026; order block shorts -0.17R (2022), -0.06R (2026); 6 of 6 shorts -0.06R (2022), -0.11R (2026).
- Replay of the ledger's 170 December Binance plans on downloaded candles: 159 fill, 87% sign agreement with the
  ledger. Both gates read bear on every December day: they would have blocked all 100 longs and kept all 73 shorts.
- 6 of 6 checks is rare in history (1.6% of intraday fills) and 54% of the bot's December trades.

## 3. Weekly long-short baskets on perps (12 versions)
230 Monday rebalances, 2020-02 to 2024-06, real funding on every leg, turnover costs.

| Version | Sharpe 1x / 2x | Max drawdown | Fails |
|---|---|---|---|
| Funding tilt, 7-day (as published) | 1.09 / 0.49 | -23.1% | 2x costs, coins |
| Funding tilt, 3-day | 1.15 / 0.51 | -23.2% | coins |
| 2-week momentum (as published) | 0.57 / -0.05 | -40.7% | nearly all |
| 1-week momentum | 0.81 / 0.07 | -34.4% | 1x, 2x, drawdown, coins |
| Funding tilt + momentum, equal risk | 1.35 / 0.70 | -16.6% | coins |

With the ten best coins taken out of the universe (SOL, BNB, AVAX, ETC, LINK and five more) the 3-day tilt falls from
Sharpe 1.15 to 0.24 and the combined book from 1.35 to 0.58. The tilt earned in 2021 (+110%) and 2023 (+48.9%) and
lost a little in 2020 and 2022. About 99% of equity turns over each week. Single legs are not tradable: long legs draw
down 88 to 90%, short legs lose 90 to 99%. Funding is about 39% of the tilt's return before costs. No holdout look.
Round 9's residual momentum reproduces exactly and stays rejected (Sharpe 0.12 at 2x costs).

## 4. The existing strategies with the entry and exit options no round had tried (25 versions)
Design only; validation 2022-08 to 2024-06 on point-in-time perps with real funding.

| Strategy | Parent on validation | Best untested option | Result |
|---|---|---|---|
| Listing Decay Short | 110 trades, +0.248R, 61.8% wins | exit above the 3-day high: -0.061R against the parent | not improved |
| Donchian v7 | 930 trades, +0.085R (2x -0.059R) | buy-stop entry: -0.006R an order | not improved |
| Crash Rebound v2 | 208 trades, +0.340R, 68.3% wins, day t -0.37 | 1h bars: +0.606R and 85% wins on validation, worse in train, t 1.27, -0.219R without the best 5 days | not improved |
| Squeeze Breakout | 504 trades, +0.197R, day t -0.83 | stop entry: -0.054R an order | not improved |
| ICT v5 | 7,627 trades, -0.250R | every version near -0.25R | not improved |

Options run: stop-order entries, `take_early` on a structural rule and an ATR trail (ICT), a loss-side "the entry
reason is gone" exit, Crash Rebound on 4h and 1h bars and as a short, Squeeze with a 1h confirmation. Six versions
raised the win rate while lowering R a trade. Listing Decay Short anatomy (182 design trades): losers that stop out do
so early (45% within 3 days); 37.5% of losers were at +0.5R first, none at +1R; trades held 2 days or less average
-0.53R and those held 20 to 60 days +0.53R. Early losers look like early winners, so an early close has little room.

## What the published sources say (web search, 2022 to 2026)
Read in full unless noted; sizes are the sources' own, mostly before costs.
- The "CTREND" trend factor (JFQA 2025, Sharpe 1.94) fell to Sharpe 0.01 in a 2026 audit that found construction
  errors. 15-minute reversal is real on 90% of 183 Binance pairs but earns 1.3 bps against a 5 bps round trip.
  Cash-and-carry basis is negative by 2026. The 22:00 to 24:00 UTC Bitcoin effect fails a 2017-26 re-run.
- Not found with credible 2022-26 evidence: BTC dominance rotation, BTC-to-alt lead-lag, liquidation reversal, open
  interest and long/short ratio predictors, funding-timestamp returns, month-turn, CME gap fills.
- On win rate: Carr and López de Prado, "no optimal trading rule" on a random walk; a small target with a wide stop
  pays only when the entry already has a mean-reverting edge. Lempérière et al.: Sharpe is roughly linear in negative
  skew, so a high win rate is paid for in tail risk. This matches rounds 3, 6, 7 and 10 here.

## Left open
- [[Crypto Delisting Notice Short]]: the paper forward test from 2026-12 is its first clean data.
- The bot's intraday limit plans: stopped by Rassam on 2026-12-07 (D-175). Swing ones stay.
- Research perp list (`data/cache/binance_vision/perp_coin_symbols.json`, built 2026-11-29, 657 perps) lacks W, S, T,
  A, D (the research `is_coin` wants two letters or more), SYRUP (the leveraged-token suffix rule) and JUP; USTC is
  left out on purpose. About 1% of the universe in families 2 to 4, not re-run. None of the seven has a notice in the
  event list. The live scan is not affected (`crypto_universe` takes one-letter coins and was fixed 2026-12-06).
- Not tested: Bybit-only coins, a 30-second announcement poll, liquidation or open-interest signals (no free
  history), market-cap ranks (liquidity rank stood in for size), memecoin and DEX rules.
