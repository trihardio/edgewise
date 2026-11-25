---
type: strategy
status: backtesting
market: commodity
symbols: [COMEX:GC1!]
timeframe: 1h
yaml: strategies/gold-daily-range-breakout.yaml
tags: [strategy, breakout, gold, stop-orders]
source: claude
updated: 2026-11-25
---
# Gold Daily Range Breakout

Built 2026-11-25 from Rassam's own idea. His words (from a screenshot): "test this strategy: gold 00:00 gmt mark the 24
hours high and low put stop orders on the high and the low with stop loss on the opposite of the range and TP 2:1 when
one order activate don't cancel the other and close all the trades and the stop orders before the daily rollover by 2 min".

**Result: engine verdict REJECT, no edge shown.** Expectancy is about zero before costs and below zero after them. Rassam
decides whether to retire it. Reports: [[2026-11-24 Gold Daily Range Breakout COMEX-GC1! 1h]] (the rule as written),
[[2026-11-24 Gold Daily Range Breakout (tuned) COMEX-GC1! 1h]] and [[2026-11-24 Gold Daily Range Breakout (tuned) COMEX-GC1! 1h improve]]
(Tuesday to Friday only, with walk-forward and Monte Carlo).

## Hypothesis
Yesterday's high and low are the places where stops and breakout orders rest. Price that breaks out of the previous day's
range with momentum should run, and the stop on the other side of the range limits the loss. Nothing here says why it would
pay on gold: a 24-hour range is about 2% of price (mean $79 over this sample), so a 2R target is about 4% away and is
rarely reached, and most trades end at the flat time.

## Rules (how Rassam's text was read)
- **Range:** the high and low of the previous 24 hours, read at 00:00 UTC = 00:00 GMT: the previous UTC calendar day
  (00:00 to 24:00). DSL: `day_high('UTC')` / `day_low('UTC')` on the last bar that closed before 00:00.
- **Orders, placed 00:00 UTC every day:** buy stop at the range high, sell stop at the range low.
- **Stop loss on the opposite side:** long stop = range low, short stop = range high. **Target 2:1** = 2R from the actual
  fill (`exit.target rr 2`).
- **No OCO:** a fill does not cancel the other order. Both legs can be open together. Each order fires once per day.
- **Flat time 16:58 New York** (2 minutes before the 17:00 rollover that is also the CME daily break; DST-aware: 21:58 UTC
  in winter, 20:58 UTC in summer). All open legs close, all unfilled orders are cancelled. Orders live from 00:00 UTC to
  that time. A leg never carries over to the next day.
- **Risk:** 1% of equity per leg, so a day can lose 2% (both legs). Notional capped at equity (config/risk.yaml says
  leverage 1 for commodities, a placeholder).
- Engine: new stop-order mode (`orders:`), see `docs/strategy-dsl.md` "Stop-order strategies" and `src/edgewise/backtest/orders.py`.

## Assumptions Rassam did not state (each one is a choice)
1. **"Previous 24 hours" = the previous UTC calendar day.** On Monday that is Sunday, and gold only trades from Sunday
   18:00 New York (22:00 or 23:00 UTC), so the Monday "range" is 1 to 2 hours. Monday legs: median range 0.52% of price
   against 1.96% on other days, and they lose (148 legs, -0.134R each, -19.9R in total).
2. **Days with no usable previous day** (the previous UTC day closed early or was a holiday) place no orders
   (`when: hour('UTC') >= 22`): 20 days.
3. **Target from the fill**, not from the level, so a gap fill keeps a 2:1 target. Stop level is fixed at the other side.
4. **Flat bar:** the bar that contains 16:58 is simulated normally, then legs close at its close (17:00 on 1h, 15m and 5m
   bars, 2 minutes after 16:58). Moving the flat time 8 minutes earlier on 5m bars changes the sum of R by 0.3 over 44 trades.
5. **Fill rules:** a bar that opens beyond the order price fills at the open (worse); otherwise at the level, plus
   slippage. A fill bar that also touches that leg's stop is counted as a stop (worst case) and flagged "ambiguous".
6. **Costs:** `config/markets.yaml` commodity tier metals, 2 bps slippage per fill, no commission (a placeholder, not a
   broker quote). Stress test: 4 bps.

## Data and its limits
- `COMEX:GC1!` = Yahoo `GC=F`, the continuous front-month **future**. 1h bars 2024-11-26 05:00 UTC to 2026-11-24 18:00 UTC
  (11,457 bars, about 2 years: Yahoo's limit for 1h). The first placement day reads a partial range (05:00 to 24:00 UTC).
  Out-of-sample = last 30% of bars, from 2026-04-23 14:00 UTC.
- A **XAUUSD CFD quotes spot**, not the future ([[CFD]]). The basis moves slowly, so levels and ranges are close, but fills,
  spread, swap and the broker's own session times differ. Nothing here was tested on spot.
- **Futures roll / stitched data:** 21 bars (on 9 days) open more than 0.8% from the previous close within 2 hours, some of
  them repeated in one day (2025-07-30, 2025-11-25): they look like contract stitching in Yahoo's series, not market moves.
  Leaving those days and the days that read them out (18 days) moves the expectancy from -0.025R to -0.029R: they do not
  drive the result.
- Bars are 1 hour. Same-bar order of events is unknown: 33 of 518 fills (6.4%) were on a bar that also touched the stop and
  were counted as stops. 15m and 5m bars exist only for the last 58 days (Yahoo's 60-day limit), see below.
- Dukascopy's free tick feed (real spot XAUUSD history) answered a plain scripted request with HTTP 429 "Too Many
  Requests" (2 of 2 requests), so it was dropped. No browser disguise was tried.

## Result (`make backtest`, 1h, 2024-11-26 to 2026-11-24, market costs, 2,000-run Monte Carlo seed 11)
| | Trades | Win % | Exp R | PF | Max DD % |
|---|---|---|---|---|---|
| Rule as written, all | 518 | 44.98 | -0.025 | 0.99 | -13.2 |
| In-sample (first 70%) | 354 | 46.33 | -0.014 | 0.97 | -12.5 |
| Out-of-sample | 164 | 42.07 | -0.049 | 1.02 | -11.8 |
| 2x costs, all | 518 | 43.05 | -0.062 | 0.88 | -24.0 |
| Tuesday to Friday, all | 370 | 48.92 | +0.019 | 1.06 | -11.0 |
| Tuesday to Friday, out-of-sample | 117 | 47.86 | +0.034 | 1.13 | -9.1 |
| Tuesday to Friday, 2x costs | 370 | 46.76 | -0.004 | 0.96 | -15.7 |

- **Gates** (config/risk.yaml, out-of-sample): rule as written passes 2 of 6 (min trades, max drawdown); fails profit
  factor 1.02 (needs 1.3), expectancy -0.049R (needs 0.15), OOS-to-IS ratio 0.00 (IS is negative), 2x costs -0.062R.
  Tuesday to Friday passes 3 of 6 (adds the OOS/IS ratio); still fails PF 1.13, expectancy 0.034R and 2x costs -0.004R.
- **Expectancy is noise-sized.** Bootstrap 95% interval (resampling days), rule as written: out-of-sample -0.19 to +0.11R,
  all trades -0.10 to +0.05R. Tuesday to Friday: out-of-sample -0.10 to +0.16R, all -0.05 to +0.09R. Zero-cost expectancy is +0.017R
  (+0.044R for Tue to Fri): the signal itself is about zero, costs push it below.
- **Walk-forward** (4 anchored folds, fixed rule): as written -0.064, +0.078, +0.017, -0.060R (2 of 4 positive); Tue to Fri
  -0.034, -0.062, +0.076, +0.047R (2 of 4). `make improve` picked Tue to Fri in-sample and got the same folds: not proven.
- **Monte Carlo** (out-of-sample legs resampled): as written 95th-percentile max drawdown 26.7% (limit 35%: pass; all trades
  41.8%: fail), 80% of runs end below the start. Tue to Fri 12.2% (pass), 31% below the start. Resampling whole days gives
  28.9% and 12.5%: the two legs of a day are not independent, but the answer does not change.
- **Long vs short legs:** long 272 trades +0.021R (PF 1.18), short 246 trades -0.076R (PF 0.83). The sides flip between
  halves: long +0.095R in-sample (199) then -0.180R out-of-sample (73); short -0.153R then +0.055R (155, 91). That is noise,
  not a long-bias edge.
- **Exits:** flat time 362 (70%), stop 121 (23%), target 35 (7%). Out-of-sample 103 / 48 / 13.
- **Both legs in one day:** 84 of 492 days with orders (17.1%); 54 of those days lost both legs. Orders placed on 492 of 729
  calendar days (216 had no bars: weekends and holidays). 466 of 984 orders were never triggered and were cancelled.
- **Daily loss limit** (3%, config/risk.yaml): worst day -2.04% of equity, 0 days at or beyond the limit.
- **Range:** mean $79.02 (1.97% of price), median $67.25 (1.77%).

### 1h against 15m and 5m (the last 58 days, 2026-09-28 to 2026-11-24)
All three granularities give the same 44 legs (rule as written): 50.0% win, +0.059R, exits flat/stop/target 28/12/4, 1
ambiguous fill, 7 days with both legs. Per-leg R differs by less than 0.001 in the matched legs. The reason is structural:
fills are at the order level, stops and targets are far (about 2% away), and the flat bar ends at 17:00 New York for every
bar size. So 1h bars are enough for this strategy; the 1h granularity costs little here, though 58 days is a small check.
Tuesday to Friday on the same window: 31 legs, +0.216R, identical across the three.

## Checked
- A plain-Python reference (own code, its own UTC-day range and `zoneinfo` flat time) reproduced the engine's 518 trades
  field for field (time, side, entry, exit, reason, R) at zero costs on 1h, and 44 of 44 on 15m and 5m.
- Unit tests `tests/test_engine_orders.py` (hand-computed outcomes: stop fill, gap fill, both legs, no OCO, flat time,
  cancel, DST for 16:58 New York, stop-first rule, levels read at the last closed bar, and that a spec without `orders:`
  gives the same trades as before).

## Not tested
Spot XAUUSD or a CFD feed (spread, swap, the broker's session); history before 2024-11; tick or 1-minute resolution for the
fill order inside a bar; other symbols (silver, FX); other flat times or range windows (not searched, to avoid tuning).

## Lesson
A breakout strategy whose target is 2R of a 2% range will mostly be a "hold the day" trade: 70% of exits were the flat
time. Both sides of a daily range being active means a whipsaw day (both orders trigger) is a loss on both legs (54 days).
The idea has no measurable edge on this data; the Monday rule ("previous 24 hours" is Sunday evening) is the only
structural finding, and removing Mondays does not make it pass.
