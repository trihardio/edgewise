---
type: research
tags: [research, crypto, backtest, exits]
source: claude
updated: 2026-11-29
---
# Crypto strategies round 3: managed exits

Rassam, 2026-11-29: "improve all strategies until they are C graded, preferrably better. i dont wanna see F again for
crypto strategies. refine them, add or remove gates. add more confluence … achieve high WR and high return though dont
remove so much that you get less signals … intraday is supposed to show up frequently. i said before add partial tps,
BE, sl+, early take profits".

Earlier rounds: [[2026-11-28 Crypto strategy lab]], [[2026-11-28 Crypto strategies round 2, survivorship-free]],
[[2026-11-28 Crypto intraday, one more try]]. None of the 29 crypto strategy files used `exit.manage`. The only managed
exit tried on crypto was a Donchian trailing stop (round 2).

## Protocol (written before any result was seen)

**Engine.** `exit.manage` now also has `lock` (SL+) and `take_early` (early take-profit). Grades use the app's own code
(`batch.detail`, `grade.grade_result`) and the gates in `config/risk.yaml`, unchanged. Stop before target or partial
inside a bar; stop moves apply from the next bar.

**Costs.** `.P` symbols pay the perp taker fee (Binance 0.05% a side; they used to pay the 0.10% spot fee). Slippage is
unchanged (2 bps BTC and ETH, 10 bps other coins) and so is funding (0.01% per 8 hours). The baseline (no managed exits)
is rerun with the new fee, so the fee change is never counted as an improvement.

**Data, 4h and faster.** Binance USDT-M perpetual candles from the public archive, delisted coins included
(`scripts/research/crypto_perp_data.py`). Entries only in months when the coin was in the top 100 by the 30-day volume
before that month. 4h bars are built from 1h bars.
- **Design:** entries before 2025-01-01. Everything is chosen here. Two halves are reported: up to 2022, and 2023-24.
- **Holdout:** entries from 2025-01-01 to 2026-10-31. One look per finalist, after its rules are frozen. Earlier rounds
  saw some of these months (about 40 coins on spot bars from 2024-12), so it is not fully unseen for old ideas.

**Data, daily swing.** Round 2's archive and its own design and holdout sets, unchanged, so grades stay comparable. The
parents already had a holdout look there, so a new version's look is a second look at the same family.

**Exit plans, the same eight for every strategy** (the strategy's own target and time stop stay):

| Plan | Partial TPs | Stop | Early take-profit |
|---|---|---|---|
| base | none | unchanged | none |
| be | none | break-even after +1R | none |
| half | 50% at 1R | break-even after +1R | none |
| thirds | 33% at 1R, 33% at 2R | break-even after +1R, +1R after +2R | none |
| slplus | none | +0.25R after +1R, +1R after +2R, +2R after +3R | none |
| runner | 30% at 1.5R | +0.25R after +1.5R, +1.5R after +3R | none |
| early | 50% at 1R | break-even after +1R | RSI(14) above 75 (below 25 for shorts), in profit by 1R |
| trail | none | trail 3 ATR after +2R | none |

**Choosing a version (design only).** It must be positive in both halves and at 2x costs, keep at least 70% of the
base version's trades a year, and have at least 100 trades. Among those: highest demo-account return, then lower
drawdown, then grade, then win rate ([[Strategy Grades]], D-093). Trades a year are always shown beside the win rate.

**New intraday ideas.** At most 12, each with a stated reason, tested on design data only. The closest ones can be
refined (gates and confluences added or removed), and every version tried is counted and reported.

**After the look.** Only a version graded C or better on the holdout can go live as a new file. Grade D or F stays
`rejected`, whatever its design result. No gate, grade rule or test window changes to lift a grade. A strategy that
cannot reach C is reported as such. Taking failed files off the list does not count as improving them.

## Amendment 1 (after design results, before any holdout look)

- **Why:** the two new intraday signals are panic reversals. Stops under 4 ATR sell the second dip, so they need wide
  stops, and with a 4 ATR stop +1R is seldom reached within 48 hours. The eight plans above barely change those trades.
- **Three plans added, for strategies with a stop of 3 ATR or more:**
  `near`: 50% at 0.5R, then SL+ to +0.25R after +1R. `nearbe`: 50% at 0.5R, break-even after +0.75R, SL+ to +0.5R after
  +1.25R. `ladder`: 33% at 0.5R, 33% at 1R, SL+ to +0.25R after +1R, and early take-profit on RSI(14) above 70 (below 30
  for shorts), in profit by 0.75R.
- **Choosing the exit plan of a finalist:** Rassam asked for managed exits, so the finalist uses the managed plan with
  the highest design demo return, as long as it keeps at least 85% of the base plan's demo return and is positive in
  both halves and at 2x costs. Otherwise the base plan stays and the note says why. On D-093's IDX rounds a partial had
  to keep 90% and a break-even stop 95%; this is looser, so base and managed results are always shown together.
- **Holdout looks:** one finalist per signal family (sweep, flush), so two looks for the new intraday strategies. Each
  look shows the chosen plan only.

## Amendment 2 (before any holdout look)

"Managed plan" means one with at least one partial take-profit, the first exit Rassam named. Read literally, amendment 1
would pick `trail` for the sweep (demo +44.4% against +43.7% for `early`), which has none of the exits he listed.

**Finalists, frozen:** `strategies/crypto-sweep-reclaim-flow.yaml` (ATR above 2.5%, plan `early`, 90% of the base
demo) and `strategies/crypto-market-flush-rebound.yaml` (all three confluences, plan `runner`, 90%).

## Other markets: the four IDX hourly strategies graded D (rule written before their results)

- Strategies: ABCD Reversal v3, RSI2 Snapback v3, Squeeze Release v3, Sweep Reclaim v3. The same 11 exit plans (RSI2
  Snapback and the others keep their own target and time stops). SL+ and early take-profit did not exist in round 5.
- Data: the saved hourly bars, 2024-12-08 to 2026-11-28, all 838 stocks, the clean filter, the batch's own 70/30 cut per
  stock (`scripts/research/idx_round7_exits.py`). Only in-sample trades are printed and used to choose.
- Choice: the plan with the highest in-sample demo return that is positive in both halves of the in-sample window and at
  2x costs. If that is the base plan, nothing changes.
- Then one official batch for each changed strategy, against its parent run on the same window and filter. It replaces
  the parent only if its grade is better and its demo return is not lower.
- **Limit:** earlier rounds already used these out-of-sample months, so even a pass is weaker evidence than a real
  holdout. Hourly IDX bars start in December 2024, so no older data exists to hold out.

## Results

**Versions tried.** New intraday signals: 80 different versions (46 with base exits, 34 with managed exits). Existing
crypto: 18 strategies on 1h and 4h bars (198 versions), 2 on 15m (22), 9 daily (72). IDX: 4 (44). US: 5 (55).

**1. Signals.** 19 were measured (12 ideas, 7 of them with a short side). Three longs moved well past the 0.30% cost after
24 hours; no short passed every check. The control (the same coin and month) showed RSI(2) in an uptrend had no edge of its
own (+0.67% against +0.70%). A 48-hour low swept and reclaimed with taker buying beat it by 1.60%, and a market-wide flush
by 1.17%. The sweep without the taker filter moved +0.58%, with it +1.45%.

**2. Stops cost the sweep most.** Average net % per trade: signal only +1.01, with ATR above 1.5% +1.67, then a 4 ATR stop
+1.50, 3 ATR +1.27 and 2 ATR +0.72.

**3. Holdout: both F.**

| | Design R | Holdout R | Holdout win rate | Holdout demo | Trades a year (holdout) | Grade |
|---|---|---|---|---|---|---|
| [[Crypto Sweep Reclaim Flow]] | +0.180 | +0.017 | 51.5% | -18.6% | 236 | F |
| [[Crypto Market Flush Rebound]] | +0.274 | -0.224 | 36.8% | -3.6% | 52 | F |

**4. Existing crypto, design data.** 1h and 4h used 60 coins, 15m the 60 coins listed longest. On 18 of these 20 strategies
no version is positive in both halves and at 2x costs. Elliott Wave 3 passes with 7 versions but makes at most +0.061R (a C
needs 0.15R). EMA200 CISD Short passes with 6 but has 11 trades a year, under the 100-trade minimum. The most frequent lose
the most: ICT Sweep CISD POI (7,969 a year) -0.125R, SMC SR Flip POI (7,010) -0.156R, ICT Silver Bullet (3,150) -0.225R.
The app's watch-only intraday list uses Capitulation Reversal (-0.157R), Sweep CISD POI (-0.125R) and Silver Bullet v2
(-0.194R), all with base exits.

**5. Daily crypto, round 2's design set.** Managed exits raise the win rate and, on trend strategies, cut the return.

| Strategy | Exits | Win rate | Demo | Drawdown |
|---|---|---|---|---|
| Donchian v3 | base | 26.5% | +450% | 19.9% |
| Donchian v3 | half | 52.4% | +115% | 18.0% |
| Donchian v1 | base | 37.3% | +346% | 15.6% |
| Donchian v1 | runner (its best plan with a partial) | 43.2% | +212% | 12.4% |
| Squeeze Breakout | base | 36.0% | +193% | 16.5% |
| Squeeze Breakout | runner (its best plan with a partial) | 46.3% | +91% | 14.7% |
| Crash Rebound | base | 61.8% | +9.0% | 13.0% |
| Crash Rebound | runner | 64.3% | +14.1% | 12.1% |

Donchian v1, v3 and Squeeze Breakout stay unchanged. Of the five rejected daily strategies, only Donchian v2 improved
(break-even, +257% against +220%), still well below v3. [[Crypto Crash Rebound]] v2 took its one look: C, +0.237R, 65.7%
wins, demo +28.6%; v1 +0.252R, 65.7%, +31.1%, C. So the managed exits were slightly worse on unseen data.

**6. IDX and US.** IDX: RSI2 Snapback, Sweep Reclaim and ABCD Reversal keep their base exits. Squeeze Release with SL+
failed out of sample (+0.010R against +0.103R). US, first grades ever: NASDAQ Gap Drift C (+0.54R, 54 trades) and NASDAQ
Harmonic PRZ C (+0.35R, 91 trades), both short of the 100-trade gate; Elliott Wave 3, RSI2 Uptrend Dip and Intraday ABCD
are F. Their exit plans were chosen in sample by the IDX rule above. Elliott v2 (break-even) failed out of sample. RSI2
Uptrend Dip's best plan made no practical difference (+33.7% against +33.3%, still +0.044R), so it got no batch.

**7. The same pattern five times out of five.** Crash Rebound v2, Squeeze Release v4 and NASDAQ Elliott v2 looked better than
their parents on the data they were chosen on and did worse on their holdout or out-of-sample test. The two new intraday
strategies fell from a design C to a holdout F. Choosing on past trades partly fits those trades.

**Not tested:** Gold Daily Range Breakout (its stop-order engine has no managed exits), live strategies graded C or
better outside crypto, and 5m bars. The crypto tests use 1-hour candles for 1h and 4h strategies.

**Tools:** `scripts/research/crypto_perp_data.py`, `crypto_round3*.py`, `idx_round7_exits.py`. Runs and looks are in
`data/results/research/crypto_round3/` (Crash Rebound's look is in `crypto_round2/looks.json`).
