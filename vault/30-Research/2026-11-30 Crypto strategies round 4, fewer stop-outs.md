---
type: research
tags: [research, crypto, backtest, exits, forward-test]
source: claude
updated: 2026-11-30
---
# Crypto strategies round 4: fewer stop-outs

Rassam, 2026-11-30: "look at closed trades, its not looking good … achieve higher WR, a lot less stoploss. improve the
strategies, make new ones, delete terrible ones, take a step back, do anything and everything to improve the
strategies."

Earlier rounds: [[2026-11-28 Crypto strategy lab]], [[2026-11-28 Crypto strategies round 2, survivorship-free]],
[[2026-11-28 Crypto intraday, one more try]], [[2026-11-29 Crypto strategies round 3, managed exits]].

## What the closed trades show (paper ledger, read 2026-11-30 about 01:55 UTC+8)

18 closed trades: one closed by hand without a strategy (+2.99R) and **17 from one strategy, ICT Sweep CISD POI (1h)**.
That strategy is `rejected`, graded D, and measured -0.125R a trade over 2020-24 before any of these trades (round 3).

| Group | Trades | Wins | Total |
|---|---|---|---|
| All from the strategy | 17 | 3 (18%) | -10.6R |
| Long | 6 | 3 | +2.2R |
| Short | 11 | 0 | -12.7R |
| Opened by the bot | 6 | 0 | -7.3R |
| Opened with the Paper button | 11 | 3 | -3.3R |

- **How it got in.** No crypto intraday strategy passes its tests, so D-117 let the scan show retired ones as "watch only".
  D-121 and D-124 then let the Paper buttons and the bot trade those rows.
- **A stop cost 1.07R to 1.39R, not 1R** (fees, slippage and fills near the stop).
- **Entries far from the plan.** Three closed trades opened 0.35R to 0.78R nearer the stop than planned, two opened 0.35R
  and 0.38R past the entry. All five lost. Five trades prove nothing about the cause, but the backtest has no such trades.
- **They are not 17 independent bets.** Several shorts opened within minutes of each other and were stopped out within
  minutes of each other, so this is closer to a few market moves than to 17 results. 17 trades can't show the true win
  rate. The case against the strategy is its 2020-24 test, not these trades.
- The saved `relative_strength` flags on crypto setups are not used. Before the fix of 2026-11-30 they could come from
  Bitcoin's return on another timeframe, so they are unreliable (not all are wrong).

## A bias in round 3's design runs

Round 3 chose its design coins by how many months each had been in the top 100 (`--limit 120`, `COINS = 160`). Of the 292
coins that were ever in the list before 2025, 172 were left out, and 58 of the 83 that later stopped trading were among
them. The 120 coins kept hold 79% of the coin-months. Coins that die are the ones a short would gain from, so this
made shorts look worse, and may have made longs look better. **Round 4 uses every coin in the point-in-time list.**

## Protocol (written before any round 4 result was seen)

**Data.** Binance USDT-M perpetual 1-hour candles, delisted coins included (`scripts/research/crypto_perp_data.py`).
Entries only in months when the coin was in the top 100 by the 30-day volume before that month. 4h and daily bars are
built from 1h bars. Actual funding from Binance's public archive: a long pays a positive rate, a short receives it, and
the reverse when it is negative. Where it is missing, both sides pay 0.01% per 8 hours. The app's engine charges every
position that flat rate, so a strategy must also pass with it.

**Costs.** 0.05% fee a side and slippage of 2 bps (BTC, ETH) or 10 bps (others) a side. Results are also shown at 2x costs.

**Windows.**
- **Design:** entries before 2025-01-01. Everything is chosen here.
- **Holdout:** entries from 2025-01-01 to 2026-10-31. One look per frozen finalist. **This is not a clean holdout.** Earlier
  rounds looked at these months for other strategies, and it is known that the market has mostly fallen lately. So a short
  that passes here is weaker evidence than one that passed on unseen data, and is reported that way.
- **Fresh:** 2026-11-01 to 2026-11-28. No backtest has used these candles (the paper trades fall in their last days).
  Shown for finalists only and never used to choose. Four weeks are too short to pass or fail anything alone.

**Part A, the ceiling.** Before writing more rules by hand, measure whether any mix of price, volume, taker, market and
funding data could pick trades with a better chance. A gradient-boosted model is trained only on earlier years (with a gap
as long as the holding time) and tested on 2022, 2023 and 2024 in turn. Every 4 hours, for each coin in the list, it
predicts the net result in R of a long and of a short. Two trade shapes are fixed now: **intraday** (stop 2 ATR of 4h
bars, target 2R, at most 48 hours) and **swing** (decided once a day, stop 2 ATR of daily bars, target 3R, at most 14
days). Entry is at the next hour's open; if a bar touches the stop and the target, it counts as a stop.
- The cut-off for a pick is the top 5% of predictions on the **training** years, never of the test year.
- **It passes** if the picks average at least +0.10R after costs in each of the three test years, stay above 0R at 2x costs,
  and number at least 100 a year. If it fails, no new intraday strategy is built from these data.
- If it passes, it is turned into a rule the strategy files can express. That rule must pass the same test.

**Part B, rule-based ideas.** At most 10, each with a reason and its parameters written down before it is tested. Shorts use
every coin, including the dead ones. Each signal is compared with the same coin in the same month, so general drift does
not count as an edge. Every version tried is counted and reported.

**Choosing a version (design only).** It must be positive in both halves (to 2022, and 2023-24) and at 2x costs, and have at
least 100 trades and 30 a year. Among those: highest demo-account return, then lower drawdown, then grade, then win rate.

**Win rate.** Always shown beside the break-even win rate for its own average win and loss, the trades a year and the share
of trades stopped out at a full loss. A closer target or a wider stop raises the win rate without adding any edge, so a
higher win rate counts only if the result in R and the demo return do not fall by a lot. Managed exits are tested beside
the plain version, as Rassam asked.

**Going live.** Only grade C or better on the holdout, using the app's own gates and grade code, unchanged. If nothing
passes, the note says so. **Removing failed strategies does not count as improving them.**

### Part A details (written before its first run)

- A coin has one open pick at a time, long or short, on the side whose prediction is further above its cut-off. The pass
  rule uses these picks. All settings are fixed in `scripts/research/crypto_round4_model.py`, which first checks that
  features don't change when later bars are removed and that outcomes match hand-worked price paths.
- Trades opened on the same day are not independent, so the t-statistic groups trades by day.

### Part B rules (the first five, written before any test)

A web search found no published test of crypto shorts that includes both delisted coins and funding, so these are tests
and not copies of a proven edge. Mirrored rules keep the live strategy's numbers. Nothing here was tuned.

| Idea | Rule | Why | Case against |
|---|---|---|---|
| **B1 Bear breakdown** (daily short) | Donchian v1 upside down: close under the prior 20-day low and the 100-day EMA, BTC under its 200-day average, 3 ATR stop. Out on a close above the prior 10-day high | Trends are the only edge found in earlier rounds, and the lists used to test shorts left out the coins that died | Short squeezes. A preprint on a long and short trend system had a Sharpe of 0.31 in bear markets against 3.42 in bull ones |
| **B2 Bear breakdown, tight** (daily short) | Donchian v3 upside down: B1's entry plus 3 of 5 mirrored confluences, 1.5 ATR stop. Out on a close above the prior 10-day high or when BTC closes above its 200-day average | Same, with the live version's filters | Same, and the tighter stop is easier to squeeze |
| **B3 Weak coins** (weekly short) | Monday 00:00 UTC, BTC under its 200-day average: short the lowest fifth by 30-day return, skipping the last day. 3 ATR (daily) stop, out after 7 days | Weekly momentum sorts with a 1-day skip are published (Springer 2025, 10.1007/s11408-025-00474-9) | That study is of momentum portfolios, not this rule. Momentum crashes are severe, and long-only momentum added nothing in round 2 |
| **B4 Bear rally fade** (4h short) | BTC under its 400-bar average, coin under its 200 EMA, RSI(14) crosses back below 60. 3 ATR stop, 2R target, out after 30 bars (5 days) | Sells a bounce inside a downtrend with a wide stop. Round 3 found tight stops cost the most | Round 3's short bounce signals failed, on lists that left out most dead coins |
| **B5 Funding extremes** (weekly) | Monday 00:00 UTC: short the highest third by 7-day average funding while BTC is under its 200-day average, long the lowest third while it is above. 3 ATR (daily) stop, out after 7 days | A long and short funding portfolio had an out-of-sample Sharpe of 0.39 in a blog's test | That test used today's coins and had a 0.81 probability of overfitting. Funding barely predicted the 7-day return (rank correlation -0.005) |

- B1, B2 and B4 run through the app's own engine, with round 3's 11 exit plans. B3 and B5 use the Part A script's outcome
  code with no target. Every engine result is also shown with the actual funding.
- The 400-bar BTC average in B4 (about 67 days) is used because the live scan loads 499 bars, so a 200-day average on 4h
  bars could never fire there.
- "7-day average funding" in B5 means the total of the rates settled in the last 7 days, because some coins settle every 4
  hours and others every 8. Part A uses 24 and 72-hour totals for the same reason. (Fixed before the first run.)
- **Open interest and long/short ratios are not tested.** The archive is about 8 GB for 500 coins over 4 years, starts in
  December 2021 for the five altcoins checked, and has missing or cut-off files around the LUNA and FTT crashes. Live history goes back
  about 30 days. A web search found no tested edge net of costs. Binance's liquidation history is reportedly
  discontinued (seen only in a search result).

## Part C, the coins the Screener really trades (written after parts A and B, before its own first run)

**Why.** Every live crypto strategy was graded on a point-in-time top 40, but the Screener looks for it on about 560
coins, so most of its setups come from coins it was never tested on. This changes no rule and tunes nothing.

- **Strategies, unchanged:** Crypto Crash Rebound v2, Crypto Trend Donchian v1 and v3, and Crypto Squeeze Breakout, each
  with its own exits. (Correction, 2026-11-30: plus the app's swing holding limits. See the independent review.)
- **Coins:** Binance perpetuals, dead ones included, grouped each month by the 30-day volume before it: **1 to 40** (the
  size tested before), **41 to 100**, **101 to 200** and **201 and below**. The last two groups are new to every round. An
  entry counts in the group the coin was in that month.
- **Windows:** design (2020 to 2024) decides. The holdout (2025-01 to 2026-10) is then looked at once for each strategy
  and group, with the rules frozen, and can only confirm. These strategies have already had a holdout look on spot top-40
  coins in an overlapping period, so ranks 1 to 40 are not a clean test. Lower ranks are new coins in months already
  looked at, and coins move together, so they are not fully clean either.
- **Decision, fixed now:** a group counts as *supported* if, in design, it has at least 30 trades, an average above 0R at
  2x costs, and both halves above 0R. It also needs a holdout average above 0R with at least 10 trades. *Failed* means a
  design or holdout average at or below 0R with at least 30 trades in that window. Anything else is *not known*.
- **What follows:** the result is shown on the setup, so Rassam can see whether the strategy was tested on coins of that
  size. The forward-testing bot leaves out *failed* groups. The Screener still lists every coin, as Rassam asked.

## Results

**No new strategy passed. The live trend strategies failed on recent perpetuals data in almost every group of coins.**
"t" groups trades by entry day.

### Part A: no model passes

| Intraday picks | Trades | Win rate (break-even) | Average | At 2x costs | t |
|---|---|---|---|---|---|
| 2022 | 4,607 | 48.6% (44.4%) | +0.069R | +0.018R | 0.80 |
| 2023 | 460 on 18 days | 58.9% (55.2%) | +0.052R | -0.019R | 0.26 |
| 2024 | 840 on 38 days | 56.5% (44.8%) | +0.180R | +0.119R | 1.12 |

921,280 rows, 292 coins and 41 features. The rule needed +0.10R in every year and more than 0R at 2x costs, so it
failed. It made money in all three years, but no t is above 1.2. It isn't turned into a strategy. **Swing** failed
clearly: +0.143R (224 trades), -0.304R (386) and -0.593R (91).

### Part B: all five ideas fail on the design data, so no holdout look was used

| Idea | Trades | Win rate (break-even) | Average | Second half (2023-24) |
|---|---|---|---|---|
| B1 Bear breakdown | 1,181 | 31.6% (45.7%) | -0.154R | -0.460R |
| B2 Bear breakdown, tight | 1,115 | 22.9% (37.4%) | -0.289R | -0.688R |
| B3 Weak coins | 1,666 | 47.7% (53.7%) | -0.045R | -0.206R |
| B4 Bear rally fade | 4,357 | 47.3% (49.5%) | -0.039R | -0.235R |
| B5 High funding, short | 2,820 | 48.9% (53.5%) | -0.035R | -0.229R |
| B5 Low funding, long | 3,990 | 42.7% (42.8%) | -0.001R | -0.056R |

- **Shorts fail even with the dead coins included and the actual funding paid.** Every short idea made money only in 2022
  and lost in the other years it traded. Shorting every coin in a bear week averaged -0.040R, so this is not only a bad
  choice of entry. B3 and both sides of B5 also did worse than the same coins in the same months without a signal (by
  0.096R, 0.057R and 0.049R).
- **A higher win rate alone is not an edge.** B2 with the `nearbe` exits won 52.8% of its trades, up from 22.9%, and full
  stops fell from 37.5% to 22.5%. It needed 61.3% wins to break even and still lost 0.098R a trade. None of the 33 runs
  of B1, B2 and B4 (11 exit plans each) averaged above 0R.
- **An error, found and fixed.** The first B1 and B2 runs used `exit_when`, which the engine reads for longs only, so their
  exit rule never ran (no exits from it in B1's 825 trades). A short needs `exit_short_when`. Those 22 runs are marked
  invalid in `runs.jsonl`. The table shows the corrected ones, which follow the rule as first written.

### Part C: what worked on 2020-24 mostly did not in 2025-26

| Strategy, by volume rank | Design: trades, average | Holdout: trades, win rate (break-even), average | At 2x costs | Result |
|---|---|---|---|---|
| **Crash Rebound v2**, 1 to 40 | 283, +0.447R | 49, 59.2% (45.4%), **+0.153R** | +0.129R | supported |
| 41 to 100 | 404, +0.436R | 87, 43.7% (42.1%), +0.024R | +0.002R | supported, close to zero |
| 101 to 200 | 346, +0.527R | 170, 42.4% (46.6%), -0.058R | -0.079R | failed |
| 201 and below | 106, +0.591R | 552, 42.2% (41.9%), +0.005R | -0.028R | not known |
| **Squeeze Breakout**, 1 to 40 | 490, +0.760R | 109, 33.0% (28.2%), **+0.115R** | +0.054R | supported |
| 41 to 100 | 570, +0.788R | 187, 21.4% (32.1%), -0.265R | -0.310R | failed |
| 101 to 200 | 647, +0.346R | 291, 21.0% (28.3%), -0.190R | -0.237R | failed |
| 201 and below | 162, +0.108R | 671, 24.3% (22.4%), +0.064R | +0.010R | not known |
| **Donchian v1**, 1 to 40 | 738, +0.551R | 226, 26.5% (36.2%), -0.192R | -0.239R | failed |
| 41 to 100 | 892, +0.521R | 299, 19.4% (33.5%), -0.331R | -0.371R | failed |
| 101 to 200 | 937, +0.241R | 518, 19.1% (37.3%), -0.365R | -0.402R | failed |
| 201 and below | 291, +0.102R | 1,276, 18.0% (20.3%), -0.090R | -0.131R | failed |
| **Donchian v3**, 1 to 40 | 777, +0.750R | 160, 23.1% (26.0%), -0.104R | -0.183R | failed |
| 41 to 100 | 942, +0.534R | 205, 15.6% (22.9%), -0.307R | -0.359R | failed |
| 101 to 200 | 1,029, +0.199R | 350, 13.1% (29.0%), -0.540R | -0.587R | failed |
| 201 and below | 343, +0.045R | 816, 12.5% (18.6%), -0.324R | -0.380R | failed |

- **Only three groups out of 16 are supported, and none strongly.** Their holdout t values are 0.82, 0.17 and 0.57, so none
  is proven. **All three depend on a few coins:** without the 3 best coins, their holdout averages fall to +0.006R (Crash
  Rebound, 1 to 40), -0.063R (Crash Rebound, 41 to 100) and -0.097R (Squeeze, 1 to 40). "Supported" means the rule was
  met, not that the edge is safe. Crash Rebound's holdout average fell from +0.447R to +0.153R in ranks 1 to 40, and to near zero in ranks 41 to
  100. In ranks 1 to 40, its gain came from 10 trades in 2026 (+0.854R); the 39 trades in 2025 averaged -0.027R.
- **Crash Rebound has far fewer independent trades than it seems.** In design, its 687 trades in the top 100 came from 86
  entry days in 38 crashes (entry days no more than 10 days apart count as one crash). 25 crashes made money. The average
  over crashes is +0.318R (t 2.54), and without the best three the average trade is still +0.304R. For 40 random trades,
  a separate script using raw hourly candles matched the three entry rules, the entry price, and the exit-rule prices or
  stop touches. It didn't check the confluences, partial exits, time stops or fees.
- **Why this disagrees with the app's grades.** Donchian v1's A comes from an older test of today's top-40 coins on spot
  prices. Round 2's list, which includes dead coins, already had it at C, with most of the edge in 2020-21. This is a
  newer period, on perpetuals. In ranks 1 to 40 the recent loss is not statistically clear for v3 (t -0.39) and is
  borderline for v1 (t -1.88). A long losing stretch is normal for a trend strategy, so this doesn't prove the edge is gone.
- **Trades per year fall a lot.** In the holdout, the supported groups had about 134 trades a year in total (Crash Rebound
  27 + 48, Squeeze 60), often on the same days. No crypto intraday strategy passes.
- **Not checked:** the fresh window (November 2026), because there is no new finalist to check. Ranks come from Binance
  perpetuals only, so coins listed only on Bybit were never tested. The portfolio return per group was not measured.

### Independent review (a separate agent, 2026-11-30)

Every number in the result tables matched the saved results, and all 16 labels follow the rule as written. The reviewer
found no lookahead and no data or warm-up error behind the weak 2025-26 results, and reproduced the crash-episode figures.
The Part A and B conclusions stand. Corrections and limits, mostly for Part C (no label was changed, and the holdout was
not looked at again):

- **"Each with its own exits" was wrong for Donchian.** Its files have no time stop, but the app's batch tests, which give
  the grades, add a 126-day limit, and from day 105 they close at the first profit. Part C tested that version, and it is
  also the one paper trades run from D-128. In design, 34 of v1's trades ended that way, at +11.4R on average, so the limit cuts short
  its biggest winners. A version without it was not tested. Crash Rebound and Squeeze have shorter limits of their own.
- **Funding.** Part C's tables and labels use the engine's flat rate for both sides, like the app's grades, not the actual
  funding. With actual funding, one failed group changes sign: Donchian v1, 201 and below, goes from -0.090R to +0.032R
  (88% of its trades covered). It keeps its label, because the protocol says a strategy must pass with the flat rate too.
- **Coins that change group.** Each group is a separate run, so a coin that changes group during a trade can have two
  trades open at once. That affects 667 of Donchian v1's 2,858 design trades, and none of Crash Rebound's. With one trade
  per coin, v1's design averages stay above 0R. The holdout wasn't checked.
- **The groups changed size.** On average, "201 and below" had 1 coin in 2023, 56 in 2024, 201 in 2025 and 303 in 2026.
  Its design result is mostly 2024 and has no first half, so "not known" there comes from missing history. Ranks 101 to 200
  averaged 73 coins in 2023 and 100 after that.
- **The labels follow the sign of noisy averages.** +0.024R (t 0.17) is supported and -0.058R (t -0.43) is failed, though
  neither is clearly different from zero. Donchian v1 for 201 and below (t -0.65) and v3 for 1 to 40 (t -0.39) also
  failed on weak evidence.
- **B3 and B5's control.** It used every day of the month, not only Mondays in the same kind of market. Shorting every coin in
  a bear week was already 0.052R below it, so about 0.044R of B3's 0.096R gap comes from the choice of coins.
- **Smaller points.** The top-100 list was cached just before a data filter changed, which made it differ by one coin in one
  month (2024-11). A few coin-months may belong to delisted Binance index products (FOOTBALLUSDT and BLUEBIRDUSDT; the
  reviewer was going from memory). Part A's cut-off comes from predictions on its own training data, and it leaves few
  trades in 2023. Its target exits pay no slippage, which helps it pass, and it still failed. For the smallest
  coins, 10 bps of slippage is probably too low.
- **Timing.** The saved times show one holdout look for each strategy, after its design run. This note was edited
  afterwards, so file times can't prove which rules were written first.

**Tools:** `scripts/research/crypto_round4.py` (funding, coin lists), `crypto_round4_model.py` (A), `crypto_round4_rules.py`
(B1, B2, B4), `crypto_round4_weekly.py` (B3, B5) and `crypto_round4_ranks.py` (C). Runs and looks are in
`data/results/research/crypto_round4/`.

## Part D, the brute-force search (written before any search agent reported a result)

Rassam, 2026-11-30: "i want you to improve the WR to more than 60% and all strategies graded B or better. brute force
and self learn to imrpove everything and improve all of the strategies", with "deploy a lot of subagents".

**Seven searches run at the same time.** Each works on its own market and uses no price, benchmark, breadth or funding data
from its cut-off date on:

| Search | Looks at | Holdout starts | Already looked at by earlier rounds? |
|---|---|---|---|
| crypto-rebound | daily longs after a fall | 2025-01-01 | **Yes**, by rounds 3 and 4 |
| crypto-trend | daily trend and momentum, long and short | 2025-01-01 | **Yes**, by rounds 3 and 4 |
| crypto-intraday | 1h and 4h, long and short | 2025-01-01 | **Yes**, by rounds 3 and 4 |
| idx-swing-improve | better versions of the daily IDX strategies | 2024-01-01 | **Yes**, the current versions were tuned on 2018-26 |
| idx-swing-new | new daily IDX strategies | 2024-01-01 | Partly, by other daily IDX strategies |
| idx-intraday | hourly IDX strategies, current and new | 2026-04-01 | **Yes**, and hourly data only starts in December 2024 |
| us-swing | daily Nasdaq-100 strategies | 2023-01-01 | **Yes** for the current files; new rules have not seen it |

- **Choosing.** The design years are split into training and validation periods in time order, with a gap as long as the
  holding time. Versions are generated and improved on training periods only; validation only picks the survivors. Every
  version tried is logged, failures included. A candidate must beat random entries on the same symbol and month with the
  same exits, and clearly beat what the best of that many tries would show by luck. It must also work at nearby settings
  and without its best symbols and months. Each search submits at most 2 finalists (idx-swing-improve 4,
  idx-intraday 3), and none is a fine answer.
- **Holdout.** The main session looks once at each frozen finalist. No agent may use the holdout. **No holdout here is fully
  clean, and the total number of versions tried is reported with every result.** Because of that, a pass only earns a place
  in the forward test. It does not prove an edge. The forward-test gates in `config/risk.yaml` still decide that.
- **What counts as reaching the target.** On the holdout, a win rate above 60% and a grade of B or better from the app's
  unchanged gates and grade code. Both are reported with the break-even win rate, the average result in R at 1x and 2x costs,
  the trades a year, the average win and loss, the drawdown and the demo-account return.
- **What may go live.** Only a finalist graded C or better on its holdout. An improved version must also grade no
  worse there than the version it replaces and return about as much or more on the demo account. A strategy below B stays
  labelled with its real grade. **No gate, cost, grade rule or test window changes, and deleting weaker strategies does not
  count as reaching the target.**

### Amendment 1: the random-entry check was biased (2026-11-30, after the first finalist's look)

- **What was wrong.** "Random entries on the same symbol and month" depends on the signal. Days before a dip include the
  fall, so random entries look too bad and dip-buying rules look too good. Days before a breakout include the rise, which does
  the opposite. Crypto-trend's "random entries beat breakouts" has this flaw, and so do part B's same-month controls.
- **From now on,** a candidate must beat at least 95% of the draws in two checks, both with the same exits: **any day** (the
  same symbol on a random day in the period) and **same day** (a random other symbol on the same entry day). The agents
  still searching have been told, and must redo these checks for candidates they already have. No rule of a candidate
  changes.
- **Timing.** US finalist F1 had passed the old check and already had its look. It then passed both new ones on the holdout
  (see results). Candidate A (IDX) has not had a look.

### Amendment 2: the US finalist on the real index list (written before that run)

- **Why.** F1's look used today's Nasdaq-100. That has two biases: stocks that fell out of the index are missing, and stocks
  that rose and joined later count for years before they joined. Random entries don't fully share them, so they can't
  remove them.
- **How.** A separate agent rebuilt the list for every date since December 2016 from public sources. It found 55 dates with
  changes: 49 confirmed by two sources, 1 by one source and 5 uncertain. The check that works back from today's list
  passes, and it matches 9 old Wikipedia lists (`scripts/research/ndx_history/`). An entry counts only if the
  stock was in the index on the entry day. Former members are priced where Yahoo still has data for their time in the
  index, under any later ticker. Any gap is reported.
- **Open trades.** A trade still open when a stock's data ended used to be dropped. If the stock was delisted before the end
  of the window, the trade now counts at the last close, because dropping it can hide a big loss. A trade open at the end
  of the window is still dropped.
- **Nothing else changes:** the frozen rules, costs, holding limits, window (entries from 2023-01-01 to 2026-11-27) and grade
  code. Since F1 has already had its look, this is a second run on the same dates, as a stricter test and not to choose
  between versions. **Its result replaces the first one, better or worse.** 2017-22 is also run on the real list, as
  background only: it cannot change the decision.
- **The rule, fixed now:** F1 is added only if this run grades it C or better. It is labelled with this run's grade. The target
  (over 60% wins and B or better) counts as met only if this run meets both. Both fair random checks are also rerun on the
  real list. F1 needs to beat at least 95% of the draws in each, or it isn't added.

### Results (2026-11-30)

**US daily, finalist F1: grade B on its one look.** Nasdaq-100, entries from 2023-01-01 to 2026-11-27. It buys
oversold stocks after Friday or Monday closes, with a 5 ATR stop and a 3 ATR target, and sells after a close above the 20-day
average. It came from about 101,000 training versions and 180 validation runs. Its 2017-22 result was reproduced first with
a separate script: 385 trades, 74.8% wins, +0.157R (the agent had 386, 74.9% and +0.157R).

| Holdout | Value |
|---|---|
| Trades, trades a year, entry days | 142, 36.3, 85 |
| Win rate (break-even) | **76.8%** (54.2%) |
| Average win / loss | +0.383R / -0.454R |
| Average result (2x costs) | **+0.188R** (+0.186R) |
| Profit factor, full stops | 2.79, 6.3% |
| t by entry day | 2.87 |
| Without the 3 best stocks and 3 best months | +0.088R |
| Demo account | +12.8%, drawdown 2.8% (121 trades taken, 21 skipped) |
| Each year | +0.090R, +0.104R, +0.245R, +0.215R (2023 to 2026) |

All 6 app gates passed (Monte Carlo drawdown is not one of them). The grade is held at B because the average win is +7.2%
net, under the 10% swing minimum. Random entries on the holdout, 200 draws each:

| Check | Random average | Random wins | Draws at or above +0.188R |
|---|---|---|---|
| Any day, same stock | +0.029R | 61.5% | 1 |
| Same day, other stock | +0.096R | 68.1% | 0 |
| Same month, same stock (biased) | -0.007R | 60.1% | 0 |

- **About half the average comes from the days,** when many stocks bounced at once. Other stocks on those days made +0.096R.
- **Not settled: survivorship bias.** Only today's members are in the list, so dips in stocks that never recovered are
  missing. Random entries don't share that advantage. A test on the index's real membership at each date comes next.
- **The Friday/Monday rule may be data-mined.** In validation, it added about 0.06R, and the agent could give no reason for it.
- **Holding the same stocks** from each entry to the close of its exit day made about as much (+4.09% against +3.73%, with
  the strategy filling stops and targets during the day). So what it adds comes from when and what it buys, not its exits.

**The deciding run for F1, on the real index list (amendment 2): grade B, so F1 is added** as
[[NASDAQ Oversold Reversal]]. These figures replace the table above.

| Entries from 2023-01-01 to 2026-11-27 | Today's list (first look) | Real list (deciding) |
|---|---|---|
| Grade | B | **B (83.7)** |
| Trades (a year) | 142 (36.3) | 164 (42.0) |
| Win rate (break-even) | 76.8% (54.2%) | **75.0%** (52.9%) |
| Average (2x costs) | +0.188R (+0.186R) | **+0.173R** (+0.170R) |
| Profit factor, full stops | 2.79, 6.3% | 2.67, 5.5% |
| t by entry day | 2.87 | 2.98 |
| Without the 3 best stocks and 3 best months | +0.088R | +0.079R |
| Demo account, drawdown | +12.8%, 2.8% | +13.3%, 2.7% |
| Random draws at or above it: any day, same day (of 200 each) | 1, 0 | 0, 0 |

- 25 of today's 101 members joined after January 2023, so today's list counted them too early. It also missed 37 former members.
- 96.7% of member days have prices. The 7 stocks without usable prices are WBD, EA, ANSS, WBA, SGEN, ATVI and SPLK.
  At the average rate they would have made about 6 trades; if all 6 were full losses, the average would be +0.132R.
  Four more full losses take it under the 0.15R gate.
- Background only, the real list in 2017-22: D (82.0), 415 trades, 74.2% wins, +0.148R, just under the 0.15R gate.
- The app's own batch (today's list) also grades it B (81.3): +0.167R over 139 out-of-sample trades.
- The US scan covered the S&P 500 and the watchlist: 419 stocks F1 was never tested on, and not 15 of the Nasdaq-100.
  The scan now includes the whole Nasdaq-100, and `universe: ndx100` limits F1 to it.

**Crypto trend: no finalist** from about 7,190 versions. On validation, 60% wins and trend profits didn't come together: with a
4 ATR stop, a 0.5R target won 68.3% of trades and made 0.00R, and a 3R target won 38.9% and made +0.34R. That version
got D, because its drawdown of 77.8% is far above the 25% limit, and it lost 0.23R without its 3 best months. Live-style
Donchian v1, v3 and Squeeze entries made -0.01R, +0.09R and -0.04R on validation.

**The finalists from the other searches.** Each design result was reproduced with the separate script first, and it matched.
Then each finalist got one look, with the app's engine, holding limits, costs and grade code. IDX runs also used the clean
filter, and each current version was run on the same window:

| Finalist (holdout) | Validation | Holdout: grade, trades, win rate (break-even) | Average (2x costs) | Without 3 best symbols and months | Demo, drawdown |
|---|---|---|---|---|---|
| **Crypto Capitulation Confirm** (2025-01 to 2026-10) | 87.2% wins, +0.81R, **8 entry days** | **D**, 70, 37.1% (32.4%) | +0.089R (+0.067R) | -0.282R | -0.2%, 5.3% |
| **IDX 52-Week High Hold v9** (2024-01 to 2026-11) | +2.59R, demo +1,332% | **D**, 260, 20.8% (11.8%) | +0.826R (+0.698R) | +0.098R | +9.3%, 24.6% |
| its current version, v8 | +0.48R, demo +104% | **A**, 370, 34.6% (20.8%) | +0.596R (+0.530R) | +0.224R | **+122.6%**, 12.8% |
| **IDX 52-Week High Hold Alt v4** | +0.92R, demo +290% | **A**, 271, 33.2% (17.5%) | +0.864R (+0.774R) | +0.047R | +24.4%, 11.6% |
| its current version, Alt v3 | +0.66R, demo +56% | **B**, 291, 30.9% (16.1%) | +0.916R (+0.789R) | +0.105R | **+60.2%**, 18.2% |
| **IDX Elliott Wave 3 Swing v11** | +0.73R, demo +206% | **C**, 228, 28.5% (15.3%) | +0.721R (+0.658R) | -0.012R | **+113.7%**, 9.6% |
| its current version, v10 (rejected) | +0.52R, demo +23.5% | **C**, 527, 26.8% (18.0%) | +0.411R (+0.365R) | -0.145R | +31.4%, 6.4% |

- **Kept: Elliott Wave 3 Swing v11 only.** It grades no worse than v10 and returns much more. It stays labelled C: it wins 28.5%
  of its trades, lost 0.09R a trade in 2026, and makes -0.01R without its 3 best stocks and months. **v10 failed its
  2009-2017 test, and v11 was not run on 2009-2014** (Yahoo's open equals its close on many 2010-14 bars).
- **Not kept.** v9 is far worse than v8 on every account measure. Alt v4 grades higher than Alt v3, but its demo return is
  less than half, and return comes first. Crypto Capitulation Confirm is D. **All six IDX versions lost money in 2026.**
- **Why big validation numbers shrank.** The crypto version's 87.2% wins came from 8 entry days in 6 crashes, and other
  coins bought on those days won 86.6%. v9's +2.59R came mostly from 2021.

**IDX daily, new: no look, because the luck check failed.** Candidate A (buying a market-wide panic) came from about 328,000
training versions, 928 scored on validation. With its rules frozen, it won 71.4% of trades (break-even 52.9%) at +0.240R
(+0.195R at 2x costs) in the engine's 2017-23 validation, on 78 entry days. It beat all 300 random draws in each
corrected check. But its day t of 1.86 beat only 15 of 24 placebo searches, its deflated Sharpe ratio was between 0.000 and
0.024, and a 10 or 50-day exit average takes its day t to 0.77 and 0.52. It is too likely to be luck.

**Crypto intraday: no look and no strategy.** About 8.3 million versions. The closest, a Monday short after
volatility falls, won 55.7% and 54.0% in 2023 and 2024 (+0.162R, +0.292R), but its day t values were 1.17 and 1.37, and
in 2023 it beat only 64% of random coins at the same bar (95% needed). One lead then got an extra check, with one version
frozen before any new check (its family had already looked good in 2023-24): shorting coins near their 20-day low while
Bitcoin's taker flow sells. It failed all four checks. Without its 3 best days it made -0.09R, its 2023-24 day t was 1.2,
and only 2 of 8 nearby settings stayed above 0R at 2x costs in both years. No Bitcoin taker-flow rule was added to the
strategy language.

**IDX hourly: no finalist** from about 373,000 versions (some early logs were deleted, so this total includes the agent's
own counts). The three closest averaged +0.48R to +0.67R, but all lost money in January to March 2026 and failed at least one
random check. One of 12 placebo searches also produced a version that passed its gates. The v3 files stay.

**Versions tried in all seven searches:** about 9.3 million, most of them crypto intraday (crypto rebound counts
150,000 entry and exit combinations). Agents counted them in different ways, so this is a rough total.

The search rules the agents were given, with this correction, are in `data/results/research/crypto_round4/search_brief.md`.
