# Forecasts over days, weeks, months and years: rules written before any result (2026-12-24)

Asked by Rassam (to-do items 1 and 2): better predictions for IDX, crypto and world markets, and for stock and coin
analysis, over the next days, weeks, months and years.

## Spans
Stocks, rates, currencies, commodities: 1, 5, 21, 63, 252 and 756 sessions. Crypto: 1, 7, 30, 91, 365 and 1,095 days.

## What is forecast
1. **Range**: the 10, 25, 50, 75 and 90% points of the move (log move; for yields the change in percentage points).
2. **Chance of a higher close.**

## Range model
Variance over h = h x (a x fast + b x medium + (1 - a - b) x slow), from daily moves: fast = exponential average with
decay 0.94, medium = half-life 63, slow = half-life 756. a and b are chosen per span and family on design data only.
The points are the past standardised moves' quantiles, own market blended with its family by the number of
non-overlapping periods: weight n / (n + k), k chosen from 0, 10, 40 on design. Only outcomes finished before the
forecast date are used; quantiles are refreshed every January.
**Baselines:** (B0) quantiles of the market's own past h-moves; (B1) the fast average alone, scaled by the square root of h.

## Direction model
Baseline: the market's own past share of up moves, blended with its family's (same weight rule, k = 10).
Model: one ridge logistic regression per span and family on: 1-month, 3-month and 12-month move over volatility, distance from the
200-day average, 5-year move (value), fast over slow volatility, the US 10-year minus 3-month yield, the VIX. Refitted
every January on finished outcomes. The final chance is half model, half baseline.

## Periods
Markets: design = forecasts whose outcome ends by 2012-12-31; test = forecasts made from 2013-01-01, read once.
IDX stocks: design = outcomes ending by 2024-06-30; test = forecasts from 2024-07-01. Delisted stocks included.
Coins: design = outcomes ending by 2022-06-30; test = forecasts from 2022-07-01. Dead coins included.

## Pass marks, on the test
- Range is adopted when its average quantile (pinball) loss is below both baselines, and the 80% band held 75 to 85%.
- A direction is called only when the Brier score beats the baseline with the 90% interval of a block bootstrap (blocks
  of at least the span, whole dates resampled) above zero, and the hit rate beats always naming the commoner side.
- Otherwise the screen shows the range and the base rate, and says that there is no measured direction edge.
- Fewer than 10 non-overlapping test periods: reported as "too few to judge", never as an edge.

Every version tried is counted in the report. The 1-session and 1-week tests overlap periods already read in earlier studies
(D-072, D-132, D-176, D-179), so they are a second look for those spans.

## Amendment 1, before any test was read (2026-12-24)
The design stage showed the range model losing to B0 at 1 and 3 years outside stock indexes. A fourth part is added: the
all-history average variance, as an alternative to the slow part for the remainder (chosen per span and family on design).
The mix grid grows from 34 to about 60 combinations. Nothing else changes.

## Amendment 2, markets, before the test was read (2026-12-24)
At 1 and 3 years the model still loses to B0 for yields, currencies and commodities on design. The plain range (standardised
by nothing, mix `[0, 0, "none"]`, k 0, 10 or 40) joins the candidates, so the design stage may choose it. The 1-day mix is chosen on every
third session, for speed; the test still reads every session. Where design data is too short to choose (crypto 1 and 3
years), the stock indexes' choice is borrowed.

## Coins: amendment C1, before any coin result, design or test (2026-12-24, coin study)
- **Universe:** every Binance spot USDT pair in the archive that is a coin (tokenised stocks and pegged coins out), fitted and
  scored on the coins in the top 250 by 30-day volume on the 1st of that month, dead ones included. Coins outside the list
  are a second table. Dates: every fifth day, so weekdays rotate.
- **A coin that is delisted** keeps its last traded price to the end of the span and stays in every score. A second table
  takes another 50% off at the delisting. A gap of more than 3 days in a pair (swap, relisting) ends one coin and starts another.
- **History:** every figure for a coin uses at most the last 1,210 days, which is what the Coin analysis page loads. The 5-year
  move is dropped for that reason.
- **Families, one scheme for all spans, chosen on design:** one family; age (under 1 year, 1 to 3, over 3); daily volatility
  (thirds of the design rows); dollar volume against Bitcoin's (thirds of the design rows).
- **Range:** the mixes in common.py; k from 0, 10, 40 and "family only"; the family quantiles as they are, or shifted to a
  middle of zero (only with "family only"). A span without design scores borrows the next shorter span's choice. A third baseline is
  reported: the family's own past h-moves pooled (B0 pooled).
- **Coins with 20 to 119 days of history:** the missing medium and long-run parts are the average of the days there are. Not used
  for choosing; scored apart, with the same pass mark (80% band held 75 to 85%), and shown only on spans that pass it.
- **Direction, two questions:** will it be higher, will it beat Bitcoin (Bitcoin left out of the second). Eight signal sets: S0 the
  list above; S1 without the US curve and VIX; S2 = S1 + Bitcoin's 1-month and 3-month move, distance from its 200-day average and
  volatility; S3 = S2 + move against Bitcoin over 1, 3 and 12 months, daily volatility, age, volume against Bitcoin's; S4 = S3 + 7-day
  funding and perp premium; S5 = S4 + share of coins above their 200-day average and momentum rank over 1 and 3 months;
  S6 = only the coin-against-coin signals of S3; S7 = S0 + S3. Ridge 0.1 or 1. Pooled over all coins or per family. The best Brier
  score on design is taken per span and question; S5 needs a market-wide scan on the page, so it is taken only when it beats the
  next best by 0.3% of the baseline's Brier score.
- The pass marks above apply to both questions. The coin test years have been read by earlier strategy studies (never for this).

## IDX stocks: amendment 1, written before any forecast was scored (2026-12-24)
Only row counts, prices faults and delisting dates had been looked at when this was written.
- **Data.** Exchange daily summaries from 2020-01-02 (round 18's cache for 2020-01 to 2021-11-22, then `idx_official.parquet`), delisted
  names included, so the design period holds the 2020 fall. Prices are adjusted for splits and rights with the exchange's reference price;
  cash dividends are not added.
- **A forecast is made** for a stock that traded that day and on at least 5 of the last 20 sessions, with 120 sessions of history.
- **What a stock that stops trading gets.** Suspended: its last price carried forward, because that is what the exchange shows. Taken private or
  merged (TURI, FREN, MASA, MFIN, EDGE): the last price, held. Removed by the exchange after a suspension: 10% of the last price from
  the removal date. The share of outcomes touched is reported.
- **Families.** Four layouts, one chosen for all spans by the average loss on design against one family: (a) one family; (b) median traded value over 60 sessions
  under Rp 1 bn, 1 to 20 bn, over 20 bn; (c) slow daily volatility under 2.5%, 2.5 to 4%, over 4%; (d) as b, with stocks priced
  Rp 55 or less apart, because Rp 50 is the regular board's floor.
- **Range.** The mix is chosen with family quantiles only (own-history blending is slow over 900 stocks), then k from 0, 10, 40 and "family only".
  Forecast dates every 3 sessions for 1 day, 4 for 1 week, 5 for 1 month, 10 above that.
- **1 and 3 years** cannot be chosen or judged on these seven years. They use Yahoo's longer history of stocks listed today (survivors only):
  design = outcomes ending by 2016-12-31, test = forecasts from 2017-01-01, moves beyond the daily price limits set to zero as unadjusted
  corporate actions. The result is also scored on the exchange data with delisted names. Both spans are reported as "few" whatever they show.
- **Direction.** Two targets: a higher close, and a better move than the IHSG. `r5y` is dropped (no history). Four signal sets, each with ridge
  0.1 and 1: S0 the plan's own; S1 = S0 + 1-day and 1-week move over volatility, distance from the one-year high, 6-month momentum rank among traded stocks, foreign
  net buying over 20 sessions / traded shares, 20-session over 120-session traded value; S2 market only (IHSG distance from its 200-day average, IHSG 1-month
  move, share of traded stocks above their 50-day average, VIX, slope) + the stock's volatility ratio; S3 = S1 + S2. One version per span and target is
  chosen on design by Brier score over all families; 8 versions x 4 spans x 2 targets (1 year borrows the 3-month choice).
- **A direction is called** for a family only when that family passes the marks above **and** all families together pass. The hit rate must
  also beat the commoner side of the test period itself.
- **One extra reading, research only:** the chosen set plus profit yield and profit surprise (round 18's monthly exchange table, used from the tenth session of
  the next month). The app has no live copy of that table, so this cannot go on the screen.
- Rounds 18 to 20 already read parts of 2024-07 to 2026-12 with other rules, so this test period is not untouched.
- Mix `[0, 0, "none"]` (no scaling) joins the coin candidates too, as in amendment 2.

## Amendment 3, markets, AFTER the test was read (2026-12-24)
Crypto at 3 years: the fitted range held 39% and, live, put Bitcoin's 80% low above today's price, because its history is one
bull run. It is replaced by volatility alone centred on today's price (all-history variance, normal points), with no chance of a
rise. Over all finished outcomes that held about 58% for Bitcoin, 83% for Ethereum, 98% for Solana. It has about one separate
period, so it is unproven and marked "few". No other span was changed after the read.

## Coins: amendment C2, before any coin result, design or test (2026-12-24, after amendment 3 for markets)
- A coin span with fewer than 3 non-overlapping design periods to score (1 year and 3 years) uses the `plain` range: normal points times the
  all-history volatility known at that date (mix `[0, 0, "all"]`), centred on today's price, and no chance of a rise. The fitted range is
  scored beside it on the test for information, and cannot replace it.
- The same fallback for coins with 20 to 119 days of history is compared with a stand-in: the family's median daily variance on
  finished rows, blended with the coin's own by days of history, weight days / (days + w), w from 0, 30, 60, 120, chosen on design.
- **Disclosure (coins):** the check of the built data printed the yearly share of coins that rose and that beat Bitcoin, 2022 to 2026 included,
  after amendments C1 and C2 were written and while the design run was starting. No forecast was scored in it, and no rule was changed after it.

## Coins: amendment C3, after design, before the coin test was read (2026-12-24)
- Design gave the four family schemes the same loss within 0.1% on average (age +0.08%, volatility -0.12%, volume -0.26% against one family),
  and the over-3-years family had no 3-month design score. **One family** is used unless a scheme gains 0.3% or more. Direction is then
  pooled too; the per-age fits stay counted as tried.

### IDX stocks: amendment 2, after the first design run, before the test was read (2026-12-24)
B1 lost by 99% at 3 months and 1 year on design. That was a fault, not a gain: a stock that sits still for weeks has a fast average near zero,
so one later move is thousands of "usual moves". Every variance part, for the model and for B1, now has a floor of 0.5% a day
(`stock_horizons.MIN_DAY`). The design choice is run again with the same grid.

## Amendment 4, markets, after the independent check (2026-12-24)
The check (`review_markets/`) matched 29 of 30 spans and found no look-ahead. Repairs, with the design choices left as frozen:
two bad Yahoo ticks (EUR/USD and USD/JPY, 2008-10-08 and 2008-12-08) are blanked and the test is scored again on the repaired
prices; one block no longer counts as a verdict; a direction call needs its hit-rate lead above noise, not a rounded tie; the base rate
is itself scored against 50/50 (`base_ok`). The commoner side in the pass mark is that of the test years, the stricter reading.

### IDX stocks: amendment 3, after the test was read (2026-12-24), so it cannot turn a fail into a pass
The Brier gain at every span came with no gain in hits and, at 1 and 3 months, with the highest stated chances rising least often. `control` in
idx_stocks.py asks whether the gain is only the half blend pulling a noisy own-stock share to the middle. The weight k of a stock's own
share is then compared on design years alone (10, 40, 160, family only) to pick what the screen shows as the usual share.

## Amendment 5, markets, AFTER the test was read (2026-12-24)
Crypto at 1 year gets the same treatment as 3 years. The fitted range held 77% but carried the 2014-2026 bull run: Bitcoin's middle
stood 49% above today's price and its top at 315,000. The coin study set 1 year to volatility alone before reading its test
(under 3 separate design periods); Bitcoin, Ethereum and Solana now follow it, so one page cannot contradict the other.

## Amendment 6, stocks and coins, after their independent checks (2026-12-24)
Both rebuilt with no look-ahead (`review_idx_stocks/`, `review_coins/`). Changed afterwards, in `after_checks.py` and the live code: stocks at 1
year use group quantiles alone; coins at 3 years are dropped (their 80% high was over 10x today's price for 214 of 380 coins, and
0.3% of outcomes closed above it); the usual share of rises gets the weight the studies meant at 1 day; a stock needs a trade in the newest session; a coin's history
starts after a gap of over 3 days (a token swap). Read with all coins' quantiles in both, the coin range is no better than
recent volatility alone (-0.1% to -3.8%, noise): what is shown is that it holds about 80%.
