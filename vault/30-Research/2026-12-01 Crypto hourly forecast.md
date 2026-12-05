---
type: research
tags: [research, crypto, forecast, intraday, brief]
source: claude
updated: 2026-12-01
---
# Crypto hourly forecast: what the last closed 1h candle says about the next hours

Rassam, 2026-12-01: "for crypto brief it doesnt have to be after daily candle close, because crypto market is open 24h.
make it last 1h close, and next hours candles prediction. make this as accurate as possible".

Earlier evidence: the daily bull or bear read showed no edge ([[2026-11-29 Crypto brief bull or bear check]]), and crypto
intraday strategies are 0 for 16 after costs ([[2026-11-30 Crypto strategies round 4, fewer stop-outs]]). Those tested
trades. This one tests a forecast: which way, and how far.

## Rules, written before any result
**Data.** Binance USDT-M perpetual 1h candles with the taker buy share, from 2020-01 (data.binance.vision). Bitcoin's 15m
candles, funding, hourly premium index, and 5-minute open interest and long/short ratios (from 2020-09). Alts are the
equal-weight average of the 50 most traded coins except Bitcoin, from the list known on the first of each month, with
delisted coins included. A forecast made at an hour's close uses only candles closed by then. Open interest and ratios
must be at least 5 minutes old.

**Periods.**
- Design: 2020 to 2023. Every choice (features, penalty, model type) is made here, with walk-forward refits.
- Test: 2024-01 to 2026-10, read once after the choices are frozen.
- November 2026: fetched only after the test is read, and reported beside it.

**Question 1, direction.** Is the close 1, 2, 3 and 4 hours from now above this close? Bitcoin and alts separately.
Probabilities from a penalised logistic regression, or boosted trees if they win on design. The models are refitted
every 3 months on earlier, finished outcomes. Compared with: the up rate of the training data, always up, always
down, the last candle repeating and the last candle reversing. The best of those hit rates is the bar.

A horizon passes only if **both** hold on the test:
1. its log loss beats the up-rate forecast's, with the 95% block-bootstrap interval (blocks of one week) above zero;
2. its hit rate beats the best simple rule's, with the same kind of interval on the difference above zero.

A horizon that fails is shown as "no direction call" in the app, never as a weak lean. Eight are tested (four horizons,
two sides), so a single marginal pass is likely to be luck. Intervals are also reported with the 95% level split over
the eight.

A higher hit rate on confident hours (probability 55% or more either way) is reported with the number of hours and
days. It is not a second way to pass.

**Question 2, range.** How far could price go? For each of the next 4 candles, the 10% to 90% band of the close; for
Bitcoin, also the highest high and lowest low reached by then. The model is a regression of log volatility on the
average over the last 1, 6, 24 and 168 hours, with the time of day and day of the week (HAR). The bands come from
past moves divided by that forecast. Compared with: the same bands scaled by the last 24 hours' volatility, and
unscaled past moves.

It passes only if on the test its pinball loss beats both, with the interval above zero, and the 80% band holds 78% to
82% of outcomes overall and 75% to 85% in every calendar year.

**Costs.** A correct direction is not a profit. One round trip costs about 0.14% on Bitcoin and about 0.3% on alts
(`config/markets.yaml`, taker and slippage), so the typical move over each horizon is shown beside them. The forecast
does not pick or size any trade.

## Frozen choices (design only, before the test was read)
- **Direction:** boosted trees on all the features (43 for Bitcoin, 46 for alts), one setting for all eight forecasts:
  learning rate 0.015, 300 trees, 8 leaves, at least 500 rows a leaf, L2 10. 176 design runs compared feature groups,
  penalties and trees. A second and last round compared 10 tree sizes and blends. Nine of them scored within 3.1 of each
  other (log loss gain 56.6 to 59.7, in 1/10,000), so the size hardly matters. One was clearly worse (49.5).
- **Design result, 2021 to 2023, not evidence of an edge:** with the first tree size, Bitcoin 1h was right 55.3% of the
  time, against 53.1% for reversing the last candle. Alts 1h was right 54.3%, against 53.2% for always up.
- **Range:** the HAR regression above, fitted with a Laplace likelihood. Bands come from the last 365 days' moves. On
  design, bands from all past moves covered the years less evenly.
- **Lookahead check:** all 89 features were rebuilt with the data cut on 2023-06-01 05:00 UTC. None of the 29,933
  earlier rows changed.
- The top-trader long/short ratio was dropped (14% of rows are missing). Open interest of zero is treated as missing.

## Results
The test was read once, on 2026-12-01, with the choices above.

**Direction: every forecast passes the rules, but the edge is small and fading.** Hit rates are in %, and the edge is in
points against the best simple rule on that test, with its 95% interval. The stricter level splits that 5% over the
eight forecasts. A confident hour is a chance of 55% or more either way.

| Forecast | Hit rate | Best simple rule | Edge | Passes | Passes split level | Confident hours right | 2026 hit / rule | Nov 2026 hit / rule | Average move |
|---|---|---|---|---|---|---|---|---|---|
| Bitcoin 1h | 53.5 | 52.2 (reverse) | +1.22 (+0.64 to +1.80) | yes | yes | 56.4 of 11,563 | 52.6 / 52.3 | 51.4 / 55.3 | 0.32% |
| Bitcoin 2h | 53.8 | 52.3 (reverse) | +1.54 (+0.88 to +2.20) | yes | yes | 55.9 of 10,860 | 53.4 / 52.7 | 54.8 / 52.8 | 0.46% |
| Bitcoin 3h | 53.7 | 52.5 (reverse) | +1.18 (+0.44 to +1.86) | yes | yes | 56.0 of 10,464 | 53.4 / 52.6 | 52.0 / 54.3 | 0.56% |
| Bitcoin 4h | 53.4 | 52.0 (reverse) | +1.32 (+0.62 to +2.05) | yes | yes | 56.0 of 9,813 | 52.4 / 52.2 | 55.3 / 56.4 | 0.65% |
| Alts 1h | 53.0 | 51.7 (reverse) | +1.27 (+0.48 to +2.07) | yes | yes | 55.1 of 8,274 | 50.8 / 51.0 | 50.7 / 52.3 | 0.59% |
| Alts 2h | 52.6 | 51.4 (always up) | +1.23 (+0.38 to +2.12) | yes | yes | 54.8 of 8,525 | 51.9 / 50.9 | 51.7 / 53.5 | 0.83% |
| Alts 3h | 52.5 | 51.4 (always up) | +1.14 (+0.19 to +2.13) | yes | no | 55.4 of 8,320 | 51.8 / 50.3 | 50.0 / 54.3 | 1.02% |
| Alts 4h | 52.5 | 51.1 (always up) | +1.35 (+0.20 to +2.44) | yes | no | 54.8 of 8,459 | 51.5 / 50.1 | 49.8 / 56.6 | 1.19% |

- In 2026 the alts 1h forecast no longer beats the best rule, and Bitcoin's is ahead by only 0.3 points at 1h.
- **November 2026 (about 695 hours a row, read after the test) was mixed.** The hit rate beat the best simple rule on
  1 of 8. That rule was picked with hindsight (always down), and one month's hit rate is only good to about 4 points
  either way. The chances still beat the up-rate forecast on log loss in 8 of 8.
- **This is not a trading edge.** Being right 53% of the time on an average 1h move of 0.32% earns far less than the
  0.14% a Bitcoin round trip costs. Alts move more (0.59%) and cost about 0.3%.

**Range: all 16 band sets pass.** On the test, the 80% bands held 78.6% to 80.2% of
outcomes, and 76.3% to 80.9% in each calendar year. Pinball loss was 3.3% to 7.5% lower than bands from the
last 24 hours' volatility, and 6.2% to 19.1% lower than unscaled bands. In November they held 76.7% to 81.0%.

**The live app computes the same numbers as the study.**
- It uses the same feature code. After the code was shared, all 89 features matched the original study exactly.
- The exported trees match scikit-learn exactly, missing values included.
- Binance's live candles equal the archive on 1,000 October hours.
- Live open interest equals the archive on 576 of 576 rows. The long/short ratio differs by a median of 0.013%,
  because the live one is rounded. Neither has a time shift.
- The live coin lists match 48 of the study's 50 coins (October and November 2026), because delisted coins are gone.
- A bug found while checking: coin requests did not wait for Binance's shared request limit. A busy minute could drop
  coins and change the alts numbers without a warning. Now they wait, and any coin still missing is named.

## How it is used
- The crypto brief is made a minute after every 1h close and shows this forecast (D-132). Each forecast is logged in
  `data/crypto-forecasts.csv` as first made, and scored when its time is up. The panel shows the live 1h record.
- It never picks or sizes a trade. The bot still records the daily closed verdict, the one that was measured.
- **Refit each quarter, next in January 2027**, because the test refitted quarterly. Steps are at the top of
  `scripts/research/crypto_hourly_study.py`. After 100 days without a refit, the brief warns.
- The test period is spent. A new idea needs new data or a new design period. Don't tune on 2024 to 2026 again.
