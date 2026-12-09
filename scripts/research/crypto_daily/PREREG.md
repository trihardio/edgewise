# Crypto next-day forecast: rules written before any result on 2024 or later

Written 2026-12-09 (UTC 2026-12-08 23:55), before any forecast was scored on 2024 or later. Rassam asked for the crypto
brief to "predict tomorrow". The hourly forecast (D-132) covers the next 4 hours only. Its test period, 2024-01 to
2026-10, has been read once for the hourly models, so nothing here is chosen on it.

## Target
A forecast is made at 00:00 UTC (time T), when a UTC daily candle closes, from data closed by T. It is for the candle
that opens at T and closes 24 hours later.

- **Bitcoin** (Binance USDT-M perpetual BTCUSDT, as in the hourly forecast): the chance that the close at T + 24h is
  above the close at T; the 10% to 90% band of that close; the 10% to 90% band of the candle's high and of its low.
  All as log moves from the close at T.
- **Alts**: the hourly forecast's definition, read from `brief/crypto_hourly.py` (`basket`, `members`, `TOP_N`): the
  equal-weight average of the 50 most traded USDT-M perps except Bitcoin, from the list known on the first of each
  month (30 days of volume before it), rebalanced every hour. Its day move is the sum of its 24 hourly log returns.
  Forecast: the chance of a higher close and the 10% to 90% band of the close. A day counts only when all 24 hours
  have at least 20 coins.

A row is labelled with its candle's OPEN day t. It holds only what is known when that candle closes (T = t + 1 day).

## Features and when each is known (UTC)
Every window is a fixed rolling window, so the live forecast (a limited download) and the study (full history) give the
same numbers. Groups:

| Group | Features | Source | Known by T because |
|---|---|---|---|
| price | Bitcoin day returns over 1, 2, 3, 5, 7, 14, 30 days in volatility units; gap to the 20, 50, 200-day average; RSI 14; close location and body of the last candle; gap to the 20-day high and low; last 4 hours' return; 1-day and 7-day realised volatility against 30-day | Binance perp 1h and 1d candles | candles that opened before T and closed at or before T |
| flow | taker buy share (1 day, 7 days, against 30 days), volume against 30 days, volume times return | same candles | same |
| funding | last funding rate, mean of the last 21 settlements, mean premium (basis) of the day, premium against its 7-day mean | Binance funding and premium index 1h candles | a settlement or candle stamped at least 1 minute before T (the 00:00 settlement at T is left out) |
| oi | open interest change over 1 and 7 days, times return; long/short account ratio change over 1 and 7 days, against its 7-day mean | Binance futures statistics, 5-minute rows (history from 2020-09) | the row stamped at or before T minus 5 minutes |
| cross | alts basket return over 1 and 7 days, alts minus Bitcoin over 1 and 7 days, share of coins up | 1h candles of the 50 coins | as price |
| verdict | the brief's Bitcoin verdict net (bull groups minus bear groups, `brief/crypto.py` checks on the perp daily candles), Fear & Greed level and 7-day change; the brief's alts verdict net (its `alt_checks` on the perp daily closes of each month's list) | brief code; alternative.me | daily candles closed by T; the Fear & Greed value stamped t (published about 00:00 UTC on t, 24 hours before T) |
| stable | total USD stablecoin supply change over 7 and 30 days | DefiLlama stablecoincharts/all | the point stamped t or earlier (one full day old at T). DefiLlama may revise history: said in the report |
| macro | Nasdaq, dollar index and gold returns, VIX and US 10-year changes of the last US session, a flag for "a session closed in the last 24 hours", VIX level, 5-session Nasdaq and dollar returns | Yahoo daily closes (the brief's `predict.download`) | a bar dated D is final at 17:00 New York on D, which is 21:00 or 22:00 UTC. Only bars dated t or earlier are used and the code asserts each bar's final time is at or before T. Live, `predict.finished` also blanks a half-finished bar |
| time | weekday of the target candle (six dummies) | calendar | always |

For alts: the same groups with the basket's own path as "price" (returns over 1 to 30 days, gap to the 20-day average,
share of coins up, spread, last 4 hours, volatility ratios) and Bitcoin's returns as "cross".

Left out, with the reason:
- **Spot ETF flows.** US spot Bitcoin ETFs began trading 2024-01-11, so there is no design-period history at all, and
  no free keyless source with history was found (Farside refuses scripts and is not spoofed; Coinglass, Glassnode,
  NewHedge and SoSoValue need a key).
- **Insider screen feeds (D-167).** They record only while the screen is watched, since 2026-12-05: no history. The
  two that have archives are already in: Binance ratios (oi group) and stablecoin supply (stable group).
- **Top-trader long/short ratio.** 14% of rows missing in the archive (hourly study).
- **Alts basket averages longer than 30 days.** The live download holds 1,000 hours.

Data faults found while counting flat bars, zeros and gaps by year (`daily_data.py sanity`), handled before any result:
- the archive lacks one Bitcoin hour (2024-10-28 20:00) for every coin: fetched from the live API (`daily_data.py patch`);
- 342 hourly premium values are exactly zero, most in 2020-21: read as missing;
- DefiLlama's supply history has 40 day moves over 2% in 2020-23 (the largest 31%), which is coverage being added:
  each day's move is capped at 2% either way;
- the archive's open interest rows for 2026-11-09 to 2026-11-15 are stamped 5 minutes earlier than the live API's
  (776 of 8,352 rows differ by more than 0.2%). The 5-minute rule above does not cover a row that is early by 5 minutes;
  on a day's move the effect is small. Reported, not corrected.

## Periods
- **Design: 2020-01 to 2023-12.** Candles begin 2020-01-01 and open interest 2020-09. Inner walk-forward: forecasts
  for 2021-01-01 to 2023-12-31, each from a model refitted on the first day of its quarter on outcomes finished before
  that day (expanding window). Every choice is made on these forecasts.
- **Test: decisions from 2024-01-01 to 2026-11-30 (1,065 days), read once** after the choices are frozen in this file
  ("Frozen choices" below is filled in before the test step runs; the test step refuses to run twice).
- **December 2026** (decisions 2026-12-01 onwards): the stored model, reported apart. A handful of days.

## Models (candidates, design only)
Direction: one specification for both sides, the one with the highest mean log-loss gain over the training up rate
across Bitcoin and alts on the design forecasts. Candidates:
- feature sets: price; price plus each other group; all;
- penalised logistic regression (`brief/predict._fit`), ridge 0.1, 1 or 10;
- boosted trees (scikit-learn HistGradientBoosting, research only): learning rate 0.03, 100 trees, L2 10, at least 40
  rows a leaf, with 2 leaves or 4 leaves.

The best candidate is frozen even if its design gain is at or below zero. The test decides.

Range: log volatility regression as in the hourly forecast (`fit_scale`, Laplace likelihood) on the realised
volatility of the last 1, 7 and 30 days (sum of squared hourly returns) and the weekday of the target candle. Bands are
the 10% and 90% quantiles of past moves divided by the forecast, from all past moves or from the last 365 days: the
one with the lower mean pinball loss on design is frozen.

## Gates (fixed here, no second specification after the test)
**Direction** passes for a side only if all three hold on the test:
1. its hit rate (chance above 50% and the close was higher, or below and lower; unchanged days left out) is above
   the best simple rule's on the same days: always up, always down, yesterday's sign, the opposite of yesterday's sign;
2. a shuffle test: the hit rate is in the top 5% of 10,000 hit rates got by shuffling the outcomes among the test days
   (seed 7, one-sided);
3. in 2026 alone its hit rate is above the base rate (the better of always up and always down in 2026).

**Range** passes for a band only if it holds 77% to 83% of the test outcomes.

Reported, not gates: log-loss gain, a 95% block-bootstrap interval (weekly blocks) on the edge over the best rule,
coverage by year, pinball loss against unscaled past moves, and days with a chance of 55% or more either way
(`crypto_hourly.UP_AT`). A direction is shown in the brief as a call only if the side's gate passed and the chance is
55% or more either way. Otherwise the brief says "no measured edge" and shows the range alone.

Four direction hit rates are not tested, two are (Bitcoin, alts): a single marginal pass is still weak evidence.

## Checks in the tests
Each feature is unchanged when later data is removed; a planted signal is found by the walk-forward and noise is not;
shuffled dates give no gain; the stored model reproduces the study's numbers on a fixed sample; the log only grows.

## Frozen choices
Filled in on 2026-12-09 from `study.py design` and `study.py range` (design forecasts 2021-01-01 to 2023-12-31, 1,095
a side), before the test step was run.

- **Direction:** all features (58 for Bitcoin, 56 for alts), logistic regression, ridge 1.0. It had the highest mean
  log-loss gain of the 50 candidates: 38.6 for alts and 15.0 for Bitcoin, in 1/10,000 (95% intervals -17.7 to 94.0 and
  -45.3 to 75.8: both include zero). 20 of the 50 had a mean gain above zero; every one of the top ten is a ridge 1.0
  or ridge 10 logistic regression, and no tree candidate is among them.
- **Design result, not evidence of an edge:** Bitcoin was right 51.0% of the days against 53.7% for the opposite of
  yesterday's sign. Alts were right 55.6% against 55.3% for always up. So the frozen model does not beat the best
  simple rule for Bitcoin even on the data it was chosen on. It is frozen and tested anyway, as written above.
- **Range:** bands from the last 365 days' moves (mean pinball loss 112.0 against 112.4 for all past moves, in basis
  points). Design coverage of the 80% bands: Bitcoin close 81.1%, high 80.0%, low 80.3%, alts close 80.2%.
- **Lookahead check:** every feature and range input was rebuilt with the data cut on 2023-06-01. None of the 1,247
  earlier rows changed, and the last row's outcome was unknown.
- **Rehearsal:** the test step's code was run on the design forecasts and gave the design numbers again, then refused
  a second run.
