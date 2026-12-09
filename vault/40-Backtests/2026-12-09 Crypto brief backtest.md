---
type: backtest
strategy: "Crypto brief: hourly forecast live record, daily verdict, next-day forecast"
symbols: [BINANCE:BTCUSDT.P, "alts basket (50 most traded USDT-M perps except Bitcoin)"]
timeframe: 1d
period: 2020-01-01 → 2026-12-08 (design forecasts 2021-01-01 → 2023-12-31; test 2024-01-01 → 2026-11-30, read once; live log 2026-12-01 → 2026-12-08)
engine: walk-forward logistic regression, log volatility regression for the range, shuffle test
verdict: partial
tags: [backtest, crypto, brief, forecast, prediction]
source: claude
updated: 2026-12-09
---
# 2026-12-09 Crypto brief backtest

Rassam asked to backtest the crypto brief with every tool, data source and confluence, and for the brief to predict
tomorrow. Until now the brief forecast only the next 4 hours ([[2026-12-01 Crypto hourly forecast]], D-132 in the
[[Decision Log]]). This note scores what the brief has forecast since it went live, then builds and measures a forecast
of the next UTC daily candle.

**Verdict.** The next day's direction cannot be called. On 1,065 test days the model was right 50.4% of the time for
Bitcoin and 49.4% for alts, and both are below the best simple rule. The next day's range can be given: the 80% bands
held 78.3% to 80.2% of the test days. The brief now carries the range for tomorrow and says "no measured edge" for the
direction. No trade is picked or sized from it.

## 1. What the brief has forecast live

The hourly forecast has logged every forecast since 2026-12-01 in `data/crypto-forecasts.csv`. Nothing was tuned on
these hours: the hourly model was fitted on data to 2026-11-01. The file was read, not written. Script:
`scripts/research/crypto_daily/live_scorecard.py`.

The log holds 944 rows: 118 hours on 9 UTC days, with no duplicate and in time order. 924 rows have an outcome. 13
stretches of hours are missing (the app was not running), the longest 18 hours.

| Side | Horizon | Scored | Not overlapping | Right | Calls at 55% | Calls right | Always up | Last candle's sign | Its opposite | 80% band held |
|---|---|---|---|---|---|---|---|---|---|---|
| Bitcoin | 1h | 117 | 117 | 46.2% | 55 | 21 (38%) | 39.3% | 59.0% | 41.0% | 76.9% |
| Bitcoin | 2h | 116 | 57 | 47.4% | 49 | 21 (43%) | 47.4% | 53.4% | 46.6% | 69.0% |
| Bitcoin | 3h | 115 | 39 | 47.8% | 39 | 19 (49%) | 46.1% | 54.8% | 45.2% | 63.5% |
| Bitcoin | 4h | 114 | 28 | 43.9% | 42 | 19 (45%) | 43.9% | 57.0% | 43.0% | 66.7% |
| Alts | 1h | 117 | 117 | 43.6% | 28 | 8 (29%) | 42.7% | 52.1% | 47.9% | 76.9% |
| Alts | 2h | 116 | 57 | 50.9% | 39 | 16 (41%) | 41.4% | 54.3% | 45.7% | 74.1% |
| Alts | 3h | 115 | 39 | 43.5% | 23 | 12 (52%) | 43.5% | 59.1% | 40.9% | 71.3% |
| Alts | 4h | 114 | 28 | 47.4% | 29 | 16 (55%) | 45.6% | 55.3% | 44.7% | 71.9% |

The sample is 8 days, not 117 hours. Horizons overlap: the 4-hour forecast made at 10:00 and the one made at 11:00
share three hours, and the hours of one day move together. "Not overlapping" counts forecasts whose windows do not
share an hour. Eight days in one falling market (Bitcoin lost 10.3% on 3 December and 13.9% on 4 December) cannot
confirm or refute a test of about 24,800 hours. What they show: in this week the forecast was below a coin flip, the plain
"last candle repeats" rule did best, and the bands were too narrow for a crash week.

**Daily verdict.** Ten daily records are saved (2026-11-29 to 2026-12-08). Scored on the next UTC candle:

| Side | Verdict | Days | Next candle up | Verdict right | Mean next candle |
|---|---|---|---|---|---|
| Bitcoin | bear | 9 | 4 | 5 | -2.37% |
| Bitcoin | mixed | 1 | 0 | no call | -1.30% |
| Alts | bear | 10 | 6 | 4 | -1.19% |

Ten days in one verdict are one run, not ten tests. D-124's measurement (no edge at 7 and 30 days) stands.

## 2. Next-day forecast: rules written first

The rules are in `scripts/research/crypto_daily/PREREG.md`, written before any result on 2024 or later.

- **Target.** Made at 00:00 UTC from data closed by then, for the candle that closes 24 hours later. Bitcoin (Binance
  USDT-M perpetual): chance of a higher close, 80% band of the close, 80% bands of the high and the low. Alts (the
  hourly forecast's basket): chance and 80% band of the close.
- **Features.** 58 for Bitcoin, 56 for alts, in nine groups: price and volatility; taker flow and volume; funding and
  basis; open interest and long/short ratio (from 2020-09); the alts basket against Bitcoin; the brief's own verdict
  nets and Fear & Greed; stablecoin supply (DefiLlama); the US session that closed before 00:00 UTC (Nasdaq, dollar
  index, gold, VIX, US 10-year, from Yahoo); the weekday of the target candle.
- **Timing.** A row holds only what is closed at 00:00 UTC. The funding settlement at 00:00 itself is left out. Open
  interest must be 5 minutes old. Fear & Greed and stablecoin supply are a full day old. A US bar is read only when it
  is dated the day before, and the code asserts it was final (17:00 New York) before 00:00 UTC.
- **Periods.** Design 2020 to 2023 (forecasts 2021-01-01 to 2023-12-31, refit each quarter on finished outcomes).
  Test: decisions 2024-01-01 to 2026-11-30, read once. December 2026 apart.
- **Gates.** Direction passes only if it beats the best simple rule on the test, is in the top 5% of 10,000 shuffles
  of the outcomes, and beats the base rate in 2026 alone. A band passes if it holds 77% to 83% of test outcomes.

**Frozen on design, before the test.** All features, logistic regression with ridge 1.0, chosen from 50 candidates
(10 feature sets, 3 penalties, 2 tree sizes) by mean log-loss gain. Bands from the last 365 days' moves.

| Design, 2021 to 2023 (1,095 days a side) | Right | Best simple rule | Log-loss gain, 1/10,000 (95% interval) |
|---|---|---|---|
| Bitcoin | 51.0% | 53.7% (opposite of yesterday) | 15.0 (-45.3 to 75.8) |
| Alts | 55.6% | 55.3% (always up) | 38.6 (-17.7 to 94.0) |

The best of 50 candidates did not beat the simple rule for Bitcoin even on the data it was chosen on. It was frozen
and tested anyway, as written. Only 20 of the 50 had a gain above zero, and no tree model was in the top ten.

## 3. The test, read once

Script: `scripts/research/crypto_daily/study.py test`. It refuses to run a second time.

**Direction: both sides fail every gate.**

| Side | Days | Right | Best simple rule | Edge (95% interval) | Shuffle p | 2026: right / base rate | Days at 55% or more, right | Typical move |
|---|---|---|---|---|---|---|---|---|
| Bitcoin | 1,065 | 50.42% | 51.36% (opposite of yesterday) | -0.94 (-3.66 to +1.70) | 0.477 | 47.31% / 51.20% | 126, 49.2% | 1.73% |
| Alts | 1,065 | 49.39% | 50.70% (yesterday's sign) | -1.31 (-5.18 to +2.80) | 0.977 | 49.40% / 50.00% | 377, 52.8% | 3.05% |

| Gate | Bitcoin | Alts |
|---|---|---|
| Beats the best simple rule | fail | fail |
| Shuffle test at 5% | fail | fail |
| Beats the base rate in 2026 alone | fail | fail |

| Year | Bitcoin right / best rule | Alts right / best rule |
|---|---|---|
| 2024 (366 days) | 50.8% / 53.3% | 51.1% / 51.9% |
| 2025 (365 days) | 52.9% / 50.7% | 47.7% / 50.7% |
| 2026 to November (334 days) | 47.3% / 51.2% | 49.4% / 50.6% |

Log-loss gain against the training up rate: Bitcoin -18.4 (interval -55.4 to 18.7), alts 14.1 (-17.1 to 45.4), in
1/10,000. Neither interval is above zero.

**Range: every band passes.**

| Band | Days | Held | 2024 | 2025 | 2026 | Mean width | Pinball loss against unscaled past moves (interval, basis points) |
|---|---|---|---|---|---|---|---|
| Bitcoin close | 1,065 | 79.72% | 78.1% | 81.6% | 79.3% | 5.29% | 7.9% lower (5.14 to 9.48) |
| Bitcoin high | 1,065 | 80.19% | 80.6% | 79.2% | 80.8% | 3.55% | 15.0% lower (7.06 to 10.99) |
| Bitcoin low | 1,065 | 78.31% | 76.2% | 79.2% | 79.6% | 3.71% | 10.0% lower (3.87 to 9.52) |
| Alts close | 1,065 | 79.25% | 75.1% | 80.5% | 82.3% | 9.36% | 2.6% lower (0.71 to 6.94) |

The alts band covered only 75.1% in 2024, and the Bitcoin low band 76.2%. A band of plus or minus 2.6% for Bitcoin and
4.7% for alts is wide: it says how far a normal day goes, not where the day ends.

**December 2026, apart** (`study.py december`, the stored model, decisions 2026-12-01 to 2026-12-08):

| Side | Days | Right | Best simple rule | Days at 55% or more | Close inside the 80% band | High | Low |
|---|---|---|---|---|---|---|---|
| Bitcoin | 8 | 3 (37.5%) | 62.5% (always down) | 1, wrong | 4 of 8 | 7 of 8 | 4 of 8 |
| Alts | 8 | 4 (50.0%) | 75.0% (yesterday's sign) | 1, wrong | 6 of 8 | - | - |

Eight days hold a crash (Bitcoin -10.3% and -13.9% on two days running). The close band missed both.

## 4. What the brief shows now

`src/edgewise/brief/crypto_daily.py` makes the forecast once, by the first hourly brief after 00:00 UTC, and logs it
in `data/crypto-daily-forecasts.csv` before the outcome is known. Later hourly briefs read the log. The brief has a
new key, `forecast_daily`: made-at and target times, and per side the chance, the bands, the gate ("failed" for
direction, "passed" for each band) and the test record. No direction is called while the gate is failed: the payload
says "no measured edge" and the range stands alone. The chance is still logged and scored each day.

The first forecast was made through this path at 00:01 UTC on 2026-12-09. The live feature row was then compared with
the study's row for the same day:

| Side | Features equal | Largest difference (in training standard deviations) | Chance live / study |
|---|---|---|---|
| Bitcoin | 52 of 58 | 0.09 (gold: Yahoo's last futures bar moved between two downloads minutes apart) | 0.5027 / 0.5025 |
| Alts | 39 of 56 | 0.09 (gold), then 0.04 (basket: the live November list shares 48 of 50 coins with the archive's) | 0.5099 / 0.5097 |

The models are stored as plain numbers in `config/crypto_daily_model.json.gz` (fitted on outcomes to 2026-12-01). The
test used a refit every quarter, so refit with the hourly model in January 2027.

## 5. Data faults found

Counted by year before any result (`daily_data.py sanity`):

| Fault | Count | Handling |
|---|---|---|
| A Bitcoin hour missing from Binance's archive, for every coin (2024-10-28 20:00) | 1 hour | fetched from the live API |
| Premium index values exactly zero | 342 hours, 244 of them in 2020-21 | read as missing |
| DefiLlama supply: day moves over 2% (coverage being added, the largest 31%) | 40 days in 2020-23 | each day's move capped at 2% |
| Archive open interest rows stamped 5 minutes earlier than the live API's (2026-11-09 to 2026-11-15) | 776 of 8,352 rows off by more than 0.2% | reported, not corrected |
| Fear & Greed day missing (2024-10-26) | 1 day | counts as average |
| Hourly log: an alts outcome scored while one coin's candles had failed | 5 of 117 hours, at most 0.15% off | reported |

The fourth row matters for the hourly forecast too: its rule "open interest must be 5 minutes old" does not cover a
row that the archive stamps 5 minutes early. Saved hourly briefs also show two environment errors in the hourly
forecast ("Too many open files", "Can't assign requested address"), each once.

## What was not tested and why

- **Spot ETF flows.** US spot Bitcoin ETFs began trading on 2024-01-11, so the design period has no data, and a
  feature cannot be chosen on the test. No free keyless source with history was found either: Farside refuses scripts
  and was not worked around; Coinglass, Glassnode, NewHedge and SoSoValue need a key.
- **The Insider screen's on-chain feeds** (D-167). They record only while the screen is watched, since 2026-12-05, so
  there is no history. The two with archives are in: Binance ratios and stablecoin supply.
- **Top-trader long/short ratio.** 14% of its archive rows are missing.
- **Liquidations, order book depth, options skew, exchange reserves.** They were not in the feature list written
  before the test, and no source was looked for.
- **Alts basket averages longer than 30 days.** The live download holds 1,000 hours, and a feature the live forecast
  cannot build was not allowed into the study.
- **A second specification.** One was frozen and tested. Trying another on 2024 to 2026 would turn the test into
  design. The window 2024-01 to 2026-11 is now read for a next-day direction model on these features.
- **Whether DefiLlama's history is what was known on each day.** It can be revised. The supply point is read a full
  day late, but a later revision cannot be seen from here.
- **Trading on the range.** A band that holds 80% is a description of volatility. Nothing here tests a strategy that
  uses it, and costs are about 0.14% a round trip on Bitcoin against a 1.73% typical day.
- **Horizons other than one day,** and single coins. The alts number is a basket average, not any one coin.
- **Wiring into the bots** (`knowledge:` entries, `make map`) and the screen for the new key were left to the lead.

Related: [[2026-12-01 Crypto hourly forecast]], [[2026-11-29 Crypto brief bull or bear check]],
[[Crypto research ledger]], [[Decision Log]].
