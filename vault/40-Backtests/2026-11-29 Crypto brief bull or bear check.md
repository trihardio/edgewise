---
type: backtest
strategy: "crypto brief (bull / bear read for BTC and alts), not a trading strategy"
symbols: [BINANCE:BTCUSDT, "alt basket: point-in-time top 50 Binance spot coins except BTC"]
timeframe: 1d
period: 2017-08-17 → 2026-11-27 (last closed bar)
engine: scripts/research/crypto_brief_check.py (same functions as src/edgewise/brief/crypto.py)
verdict: no edge shown
tags: [backtest, crypto, brief, btc, alts, null-result]
updated: 2026-11-29
source: claude
---
# 2026-11-29 Crypto brief bull or bear check

Question: when the crypto brief (D-124, `src/edgewise/brief/crypto.py`) says Bitcoin or alts are **bull**, **bear** or
**mixed**, did the next 7 and 30 days differ from an ordinary day?

**Answer: no edge shown.** Bull days beat bear days by a margin clearly above zero in only one of eight tests (alts, 7
days, to 2022), and that one did not hold from 2023. The read describes what already happened. Use the brief as a
plain-language summary of the trend, not as a signal. This does not prove that the read is worthless: the ranges are wide.

## Method
- **One code path.** The checks are causal functions over a whole history. The live brief reads the last row; this
  script runs them for every past day. A truncation test (`tests/test_crypto_brief.py`) proves that cutting the data
  at day T leaves every earlier verdict unchanged.
- **Checks and thresholds** are the conventional values in `config/crypto_brief.yaml`, fixed before any measurement,
  never tuned. BTC: trend (price vs 200-day; 50-day vs 200-day; last closed weekly close vs 20-week SMA and 21-week
  EMA), structure (last two confirmed daily swing highs and lows, 5 bars each side), momentum (30-day return, +-2%),
  volume (on-balance volume vs its 20-day average), positioning (7-day average perp funding per 8 h: above 0.03% bear,
  below 0 bull), sentiment (Fear & Greed: 20 or lower bull, 80 or higher bear). Alts: trend (basket vs its 50- and
  200-day average), breadth (share of coins above their own 50-day: above 55% bull, below 45% bear), momentum (basket
  30-day return, +-2%), versus Bitcoin (share beating BTC over 30 days: 50% or more bull, 25% or less bear; basket/BTC
  ratio vs its 50-day average as a free stand-in for BTC dominance; ETH/BTC vs its 50-day average) and the Bitcoin
  verdict. A group votes once (sign of its bull minus bear checks); a verdict needs 3 groups voting; net of 2 or more
  groups = bull, -2 or less = bear, else mixed.
- **Entry** at the NEXT day's open after the verdict day. Return k = close of day t+k / open of day t+1 - 1, k = 7 and
  30. No fees, no slippage: this measures the read, not a trading system, and a "bear" row is the return of holding,
  not of shorting.
- **Periods**, fixed in advance: up to 2022-12-31, and 2023-01-01 onwards. Nothing was tuned on either, so the second
  period is a **stability check, not a tuned out-of-sample test**.
- **Baseline** = every day of the same period that has a verdict (all-days average).
- **Overlap.** Daily 7- and 30-day windows overlap, so `days` overstates the sample. `runs` (unbroken stretches of the
  same verdict) shows how few separate stretches there are. The test that counts is **bull minus bear**: a circular
  block bootstrap (60-day blocks, twice the longer holding time; 5,000 draws; fixed seed) with a 95% range. The method
  and the pass rule were fixed before its results were seen: an edge needs the whole range above zero in **both**
  periods for the same holding time.
- **Alts basket.** Equal-weight, point-in-time: on the first of each month the 50 Binance spot USDT coins (BTC
  excluded) with the most quote volume over the 30 days before it, delisted coins included, with the stablecoin, wrap,
  fiat and tokenized-stock filters of `scripts/research/crypto_pit_data.py`. The cached bars (data.binance.vision) were
  already on disk; nothing was downloaded. Forward return: bought at t+1 open, held without rebalancing; a coin delisted
  before the exit is closed at its last close; a coin with no bar at t+1 is skipped. The daily basket index used by the
  checks is chain-linked from coins that have both days' closes, so a coin that joins never makes a jump.
- **Data.** BTC: Binance spot BTCUSDT daily, 2017-08-17 to 2026-11-27. Funding: Binance USDT-M BTCUSDT settlements from
  the archive, **from 2020-01-01 only**. Fear & Greed: alternative.me, **from 2018-02-01** (free; the source asks for
  attribution next to the data). The API gives each day's value at 00:00 UTC (its `time_until_update` points to the next
  midnight), so a day's value is used for that day's verdict (how the provider computes it: unverified).

## Coverage: what was missing in the early years
Share of days with a vote (percent), and the first day with one.

| BTC check | First vote | to 2022 | 2023 on |
|---|---|---|---|
| price vs 200-day | 2018-03-04 | 89.9 | 100.0 |
| 50-day vs 200-day | 2018-03-04 | 89.9 | 100.0 |
| weekly vs 20-wk / 21-wk | 2018-01-07 | 92.7 | 100.0 |
| structure | 2017-10-07 | 97.4 | 100.0 |
| momentum | 2017-09-16 | 98.5 | 100.0 |
| volume (OBV) | 2017-09-05 | 99.0 | 100.0 |
| funding | 2020-01-07 | 55.5 | 100.0 |
| Fear & Greed | 2018-02-01 | 91.3 | 99.9 |

BTC groups voting per day: 5.34 on average to 2022, 6.00 from 2023. Verdict days overall: mixed 1,307, bull 1,169,
bear 863, none 51 (the first 51 days: fewer than 3 groups). Alts: trend50 from 2017-11-19, trend200 2018-04-18,
breadth and beat-BTC 2018-07; 4.69 groups on average to 2022, 5.00 from 2023. Alt verdict days: bear 1,739, bull 1,201,
mixed 375, none 75. In late 2017 a BTC verdict rests on only 3 groups (structure, momentum, volume), so it is noisier.

## Results: Bitcoin (percent)
| Period | Verdict | Days | Runs | Next 7d mean | 7d up | Next 30d mean | 30d up |
|---|---|---|---|---|---|---|---|
| to 2022 | bull | 591 | 78 | 3.18 | 57.9 | 13.17 | 60.4 |
| to 2022 | bear | 567 | 95 | 0.71 | 52.7 | 1.20 | 52.7 |
| to 2022 | mixed | 754 | 169 | -0.35 | 47.6 | 1.52 | 43.9 |
| to 2022 | **all days (baseline)** | 1,912 | | 1.05 | 52.3 | 5.03 | 51.6 |
| 2023 on | bull | 578 | 69 | 1.09 | 54.0 | 3.66 | 56.4 |
| 2023 on | bear | 289 | 54 | 0.67 | 51.2 | 3.07 | 63.9 |
| 2023 on | mixed | 553 | 119 | 0.68 | 51.5 | 3.98 | 55.0 |
| 2023 on | **all days (baseline)** | 1,420 | | 0.85 | 52.5 | 3.68 | 57.3 |

Medians of the baseline: 7d +0.56 / +0.25, 30d +0.76 / +2.06 (to 2022 / 2023 on).

## Results: alts basket (percent)
| Period | Verdict | Days | Runs | Next 7d mean | 7d up | Next 30d mean | 30d up |
|---|---|---|---|---|---|---|---|
| to 2022 | bull | 741 | 45 | 3.03 | 61.0 | 12.97 | 57.4 |
| to 2022 | bear | 930 | 54 | -0.56 | 47.5 | 17.85 | 41.1 |
| to 2022 | mixed | 217 | 89 | 0.22 | 51.6 | 5.69 | 50.2 |
| to 2022 | **all days (baseline)** | 1,888 | | 0.94 | 53.3 | 14.54 | 48.5 |
| 2023 on | bull | 460 | 36 | 0.54 | 50.9 | -1.60 | 40.9 |
| 2023 on | bear | 802 | 62 | -0.79 | 44.0 | -0.15 | 42.7 |
| 2023 on | mixed | 158 | 87 | -0.69 | 41.8 | -3.17 | 36.7 |
| 2023 on | **all days (baseline)** | 1,420 | | -0.35 | 46.0 | -0.97 | 41.4 |

Medians of the baseline: 7d +0.86 / -1.00, 30d -1.26 / -3.16. The to-2022 mean 30d (+14.54) is far above its median
(-1.26): a few huge alt rallies drive the mean, so read the means with that in mind.

## Bull minus bear (percentage points, 95% range): the test that counts
| Side | Held | To 2022 | From 2023 | Edge in both? |
|---|---|---|---|---|
| BTC | 7 days | +2.47 (-1.12 to +5.38) | +0.43 (-2.32 to +2.87) | no |
| BTC | 30 days | +11.96 (-0.75 to +23.01) | +0.60 (-5.02 to +5.80) | no |
| Alts | 7 days | **+3.59 (+0.20 to +6.77)** | +1.33 (-0.99 to +3.34) | no |
| Alts | 30 days | -4.88 (-45.73 to +21.58) | -1.46 (-8.99 to +5.43) | no |

## Run starts, and why one mean per run is not evidence
A run's length depends on the prices that came next: a short bull run is often short *because* price fell. Counting
each run's average once therefore looks ahead and makes bull look worse than it was, so the run-mean columns are kept
only as a record. The first version of this note used them as its main argument, which was wrong. The run-start columns
are fair, because the first day of a run is known at the time.

| Side | Period | Verdict | Runs | Run-mean 7d | se | Run-mean 30d | se | Run-start 7d | Run-start 30d | 30d up |
|---|---|---|---|---|---|---|---|---|---|---|
| BTC | to 2022 | bull | 78 | -2.05 | 1.08 | 5.96 | 3.81 | -0.66 | 8.60 | 47.4 |
| BTC | to 2022 | bear | 95 | 1.18 | 0.93 | 0.78 | 2.02 | -0.46 | -0.27 | 49.5 |
| BTC | to 2022 | mixed | 169 | -0.25 | 0.76 | 4.10 | 2.33 | 0.12 | 3.76 | 45.6 |
| BTC | 2023 on | bull | 69 | -1.25 | 0.71 | -0.48 | 1.77 | -0.21 | 1.01 | 46.4 |
| BTC | 2023 on | bear | 54 | 2.96 | 0.85 | 5.79 | 1.84 | 2.15 | 4.85 | 68.5 |
| BTC | 2023 on | mixed | 119 | 0.71 | 0.54 | 2.53 | 1.33 | 0.22 | 2.30 | 49.6 |
| Alts | to 2022 | bull | 45 | -0.37 | 1.90 | 6.45 | 4.63 | 4.11 | 13.27 | 60.0 |
| Alts | to 2022 | bear | 54 | 1.42 | 1.23 | 7.30 | 5.54 | -3.52 | -2.71 | 31.5 |
| Alts | to 2022 | mixed | 89 | -0.22 | 1.65 | 3.47 | 3.60 | -0.18 | 3.07 | 48.3 |
| Alts | 2023 on | bull | 36 | -3.36 | 1.23 | -10.66 | 2.70 | -0.71 | -4.52 | 33.3 |
| Alts | 2023 on | bear | 62 | 0.50 | 0.99 | 2.08 | 3.01 | -2.42 | -1.20 | 43.5 |
| Alts | 2023 on | mixed | 87 | -1.77 | 1.06 | -4.05 | 2.31 | -1.68 | -4.03 | 37.9 |

## Reading the numbers
- **Bitcoin, day-weighted:** bull above baseline above bear on the 7-day mean in both periods, but in 2023 on the gaps
  are 0.2 points (bull 1.09, bear 0.67, baseline 0.85). On 30 days, bull is +8 points over baseline to 2022 and equal
  to it from 2023 (3.66 vs 3.68), and bear's 30-day up-rate in 2023 on (63.9%) is **higher** than the baseline's
  (57.3%). The to-2022 gap is carried by a few long runs: its range includes zero (above).
- **Bitcoin, run starts:** no skill (bull run starts: -0.66 / -0.21 over 7 days).
- **Alts:** the 7-day day-weighted ordering holds in both periods (bull 3.03 and 0.54, bear -0.56 and -0.79, against
  baselines of 0.94 and -0.35), but the 2023-on gap over baseline is about 0.9 points for bull and 0.4 for bear, with
  36 and 62 runs. On 30 days the order breaks in both periods (bear +17.85 vs baseline +14.54 to 2022; bull -1.60 vs
  -0.97 from 2023).

**Verdict:** no edge shown, because no gap between bull and bear is clearly above zero in both periods. Alts over 7 days
came closest: the gap is positive in both periods, but from 2023 its range includes zero. Keep the brief as a description
of the trend and the crowd (and of what the checks disagree on), not as a reason to enter. The forward-testing bot
records each verdict with its trades but never uses it to pick or size them, so its forward results can test this again.

## Limits
- Not a tuned out-of-sample test: the thresholds were conventional values, but the periods and the checks were chosen by
  the spec, not found. A different period split could read differently.
- Overlapping windows: day counts are not independent samples, so use the bull-minus-bear ranges. About 54 to 169 runs per cell, 36 for alt
  bull from 2023.
- Few market cycles: the to-2022 sample spans about two boom-bust cycles (2017-18, 2020-22), so a handful of long trends carry its means.
- Alts history uses the **point-in-time top 50 by spot quote volume** (any USDT pair); the live brief ranks today's
  most traded coins that also have a Binance perpetual (`crypto_universe.top`) and uses those coins' own past for the
  averages, so the live basket is a survivor list and leans a little bullish against the measured history.
- The alt basket mean is sensitive to outliers (see medians). Holding without rebalancing, closing delisted coins at
  their last close, and skipping a coin with no bar at t+1 are small survivorship and execution choices.
- No fees, slippage or funding paid on the held position; no shorting.
- Funding exists only from 2020-01 and Fear & Greed from 2018-02, so before then fewer groups voted (above).
- The live brief reads the running daily candle for its price checks; the history never could, so the live read on a
  day that has not closed is provisional and was not measured.
- Binance's own market data only; no other venue was compared.

## Reproduce
`.venv/bin/python -I scripts/research/crypto_brief_check.py` (add `--write` to rewrite `evidence` in
`config/crypto_brief.yaml`, which is what the brief shows). Related: [[Market Theories]],
[[2026-11-28 Crypto strategies round 2, survivorship-free]], [[Decision Log]] D-124.
