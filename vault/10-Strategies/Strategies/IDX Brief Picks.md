---
type: strategy
status: rejected        # idea | spec | backtesting | rejected | forward-testing | live | retired. Failed every gate but trade count; the brief still shows the picks as a paper watchlist only
family: Hybrid
markets: [idx]
timeframes: [1d]
code: src/edgewise/brief/build.py   # SCORES and the pick rules; thresholds in config/brief.yaml → picks (no strategies/*.yaml: it is not a DSL strategy)
backtests: ["[[2026-11-24 IDX Brief day-by-day]]"]
tags: [strategy, idx, brief]
source: claude
updated: 2026-11-24
---
# IDX Brief Picks

Two rules that choose the intraday and swing picks in the [[IDX Daily Brief]]. **Verdict: FAIL.** Both lose after costs, in-sample and
out-of-sample. The brief shows them as a ranked watchlist labelled "Not validated · paper only". Decision: [[Decision Log]] D-038.
Full tables, the ten ranking families and the research log: [[2026-11-24 IDX Brief day-by-day]].

## Edge hypothesis
- **Swing (the deck's logic):** the CreepyStocks deck's "priority" tier holds stocks above both moving averages, in accumulation, not
  too volatile and not stretched. Ranking those by money flow should find the stocks large buyers are carrying up. The losers would be
  retail sellers who exit into steady buying.
- **Intraday:** a weak close with money still flowing in over 20 sessions should bounce the next day (short-term reversal). Nanda et al.
  (Investment Management and Financial Innovations 23(4), 2026; Jul 2021 to Sep 2023) report reversal, not momentum, across the
  close-to-open interval in Indonesian stocks.
- **Why they were expected to work:** the deck is a professional product, and IDX is retail-heavy with a published reversal effect.
  Neither argument survived costs (see below).

## Concepts used
- Money flow: Chaikin money flow, `sum((2 * clv - 1) * value) / sum(value)`, where `clv` is where the close sits in the day's range
  (0 = low, 1 = high). A free stand-in for the deck's Stockbit broker summary; see [[IDX Daily Brief]].
- [[Position Cost Distribution]] is not used by the picks.

## Universe & timeframes
IDX stocks, daily bars, from the exchange's own daily summaries (982 stock codes, delisted ones included), 2021-11-23 to 2026-11-23.
Picks need a daily value of at least Rp20B and a price of at least Rp200. In-sample 2022-06-01 to 2025-05-31; out-of-sample
2025-06-01 to 2026-11-23, run once after the rules were frozen.

## Session / time filter
The brief is built from data known at 16:30 Jakarta (the post-closing session ends 16:15). The first fill possible is the next day's
open, so every entry is the next open. No intraday timing rule.

## HTF bias rule
None on the picks. The risk map's tier (priority, speculative, wait, defensive) is the only structure filter, and only for swing.
A switch-off after a bad S&P 500 night was tested after freezing and did not help (both rules lose in every S&P 500 bucket), so none was added.

## Setup conditions (all must be true, all computable)
**Rule A, intraday.** Top 5 by `weak_close_flow` = `z(-clv) + z(flow20)` (z-scores across that day's candidates), with daily value at
least Rp20B and price at least Rp200.

**Rule B, swing.** Top 3 by `priority_flow` = `z(flow) + z(-atrp)` among stocks in the **priority** tier, same value and price floors.
- `flow` = 0.6 x 20-session Chaikin money flow + 0.4 x 5-session; `atrp` = ATR(14) as a share of the close.
- Priority tier = above MA20 and MA50, an accumulation label (`flow` of +0.10 or more; +0.30 or more is "big accumulation"), ATR at most 5% of the close, and
  no more than 10% above MA20. The universe first needs a median daily value of Rp10B over 20 sessions and a price of at least Rp100.

## Entry trigger
Next open after the brief's day, with one tick of slippage against the buyer.

## Stop loss
A: 0.75 ATR from the entry. B: 1.5 ATR from the entry. ATR is the 14-session ATR on the signal day.

## Exits (targets, time stop, opposite signal)
A: target 1.5 ATR, out at that session's close. B: target 3 ATR, out after 10 sessions at most (median 6 held out-of-sample).

## Trade management (break-even, partials, trailing)
None.

## Position sizing
Paper only. Plans are sized from `paper_equity_idr` (Rp100,000,000, a placeholder) in `config/brief.yaml`, in lots of 100 shares.
The brief places no order.

## Filters (news, volatility regime, liquidity)
Liquidity floors above. News is not a filter (old headlines cannot be replayed without look-ahead).
Fundamentals are not a filter either. Three annual-report flags did not separate good from bad trades on 1,869 IDX
trades (D-092). Since 2026-12-05 (D-159) each pick in the newest brief carries a **fundamental read**
(`research/fundamental.py`, field `fundamentals`), shown next to the chart and the trade plan:
- **Fundamentally strong?** Yes / Partly / No, from 1-5 scores on revenue growth, operating margin, earnings quality,
  balance sheet and return on equity. A loss year, negative equity or earnings quality at 1 always means No. The
  price is stated apart (P/E on core profit), because a strong company can still cost too much.
- **Next months:** the newest quarter against the same quarter a year earlier (Improving / Mixed / Weakening).
- **Next years:** the fiscal-year record Yahoo carries, about four years (Growing / Uneven / Shrinking).
- Tiles: revenue and profit growth a year, latest quarter profit, return on equity, P/E on core profit, net cash or
  net debt, dividend yield, and an analyst target only when at least 5 analysts give one.
Read it as the company's record, not a forecast. It never filters, ranks or sizes a pick. Past days have no read,
because today's statements would leak into them.

## Parameters
| Name | Default | Range tested | Why |
|---|---|---|---|
| intraday `max` / swing `max` | 5 / 3 | fixed | the deck shows a few names, not a basket |
| `min_value` | Rp20B a day | fixed | one tick is 0.44% of the price at the median, so thin names cost more |
| `min_price` | Rp200 | fixed | below Rp200 the tick is Rp1, which is 0.5% or more of the price |
| intraday `score` | `weak_close_flow` | 5 families, in-sample | best of five, still -0.47R |
| swing `score` | `priority_flow` | 5 families, in-sample | the deck's own logic; `deep_pullback` was 0.1R less bad but picks defensive-tier names |
| stop / target ATR (A) | 0.75 / 1.5 | fixed | 2R shape |
| stop / target ATR (B) | 1.5 / 3.0 | fixed | 2R shape |
| `max_days` | 1 / 10 | fixed | day trade / two weeks |

## Expected profile
As built, the expected result is a loss: -0.34R per intraday trade and -0.36R per swing trade out-of-sample. Win rates were 26.7%
(intraday) and 33.3% (swing).

## Known weaknesses / failure modes
- **The open is the top of the day on average.** For liquid stocks the open-to-close move averages -0.10% (exchange data) while the
  overnight gap averages +0.14%. On hourly bars the day's high falls in the first hour on 64% of stock-days and the low on 54%.
- **Costs are about 1.3% a round trip** (fees 0.15% buy and 0.25% sell, plus one tick each way, one tick being 0.44% of the price at the
  median). Fees alone still lose: intraday -0.24R in-sample, -0.17R out-of-sample; swing -0.24R and -0.26R.
- **The universe fell.** An equal-weight basket of liquid stocks lost 31% in-sample while the IHSG was flat (+0.4%); the IHSG then fell
  28% out-of-sample. Long-only picks carried that drift.
- **No other long idea tested was better:** ten ranking families (all negative in-sample), dip-buying with limit orders (-0.3% to -0.6% a
  fill), buy-the-close and sell-the-open (all liquid -0.26%), swing breakouts, pullbacks, momentum and low volatility (none stable after fees).
- **A false positive worth remembering:** buying a stock that opens 3% or more below its previous close looked like +1.0% until days locked
  at the lower price limit (about 1 in 4 of those days: no buyer to sell to) were modelled; then -0.9% with a worst case of -71%.
- **Foreign flow did not help.** Foreign net buying over 5 or 20 sessions did not predict the next 1 to 10 sessions. The foreign share of
  trading separated stocks (lowest tenth -2.3% over 10 sessions after fees, highest tenth -0.5%): an avoid signal, not a buy signal.
- **Risk-map tiers did not separate in-sample** (priority -0.52% over 10 sessions, defensive -0.50%). Out-of-sample: priority -0.34%,
  speculative +0.20%, wait +0.22%, defensive -1.03% (gross).

## Results
| Run | Period | IS / OOS / WF | Trades | PF | Max DD | Expectancy (R) | Verdict |
|---|---|---|---|---|---|---|---|
| A intraday, fees + 1 tick | 2022-06 to 2025-05 | IS | 3,590 | 0.22 | 100.0% | -0.47 | FAIL |
| A intraday, fees + 1 tick | 2025-06 to 2026-11 | OOS | 1,790 | 0.32 | 99.8% | -0.34 (-0.58 at 2x costs) | FAIL |
| B swing, fees + 1 tick | 2022-06 to 2025-05 | IS | 1,851 | 0.46 | 99.9% | -0.38 | FAIL |
| B swing, fees + 1 tick | 2025-06 to 2026-11 | OOS | 892 | 0.51 | 96.5% | -0.36 (-0.54 at 2x costs) | FAIL |

The backtest note reports no walk-forward for these rules. A max drawdown near 100% means the replayed equity nearly went to zero.

**Gates** (`config/risk.yaml → backtest_gates`, out-of-sample):

| Gate | Threshold | A intraday | B swing |
|---|---|---|---|
| min_trades | 100 | 1,790 pass | 892 pass |
| min_profit_factor | 1.3 | 0.32 fail | 0.51 fail |
| max_drawdown_pct | 25 | 99.80 fail | 96.53 fail |
| min_expectancy_r | 0.15 | -0.34 fail | -0.36 fail |
| min_oos_to_is_ratio | 0.5 | n/a fail | n/a fail |
| must_survive_2x_costs | > 0 | -0.58 fail | -0.54 fail |
| monte_carlo_dd95_max_pct | 35 | 99.88 fail | 98.10 fail |

## What would have to change to retest
- **Order-book or broker-summary data.** Not tested because it needs paid data: which broker bought, the order book, the running trade.
  The free stand-ins (Chaikin flow, foreign net figures) did not predict returns. This is the one untested ingredient of the deck.
- **A different entry than the open.** Entries after the first hour with hourly stops were not tested: hourly bars cover only two years
  and the first-hour effect (-0.14%) is a tenth of the round-trip cost. A live intraday feed would be needed to act on it.
- **Buying strength before the upper limit** needs live intraday data and is the classic pump chase; not tested.
- **Short selling** is not available to a retail cash account, so the short side of any reversal rule cannot be traded.
- **A fresh out-of-sample.** The 2025-06 to 2026-11 period was used once. Any new rule needs a forward test (30 sessions in the brief's
  scorecard) rather than that period as its proof. Moving this note to `forward-testing` needs every `backtest_gates` item to pass first.

## Changelog
- 2026-11-24: created. Rules frozen after the in-sample comparison of ten ranking families; out-of-sample run once. Status rejected, picks kept as a paper watchlist (D-038).
- 2026-12-05: each pick in the newest brief gets a fundamental read (D-159). It is a reading aid, not a filter.

## Correction 2026-11-25: bars were flattened where the exchange published no opening price
Found while measuring candlestick patterns ([[Candlestick Patterns]]). The exchange's daily summary leaves `OpenPrice`
at 0 for many stocks. Until late 2024 only about 45 large names had one (45 of 777 traded stocks on 2023-03-15); the
share of traded rows with an open rose from 5% in Q3 2024 to 56% in Q1 2025 and is about 75% now. The likely reason is
that the field is the pre-opening auction price, which exists only when a stock matched there (inferred, not confirmed). The loader treated a zero open as "did not trade" and replaced the open, the high **and** the low
with the close. On 36.1% of liquid stock-days (48,065 of 133,077) the bar was therefore flat (high = low): a stop or target could
only be hit at a close, and the "next open" a pick was entered at was really that day's close.

Fixed in `src/edgewise/brief/data.py` (test in `tests/test_brief.py`): the high and low are always kept; a missing open
is taken from Yahoo's bar, rescaled to the exchange's close (Yahoo's open is within half a tick of the exchange's on
99.7% of the 299,560 rows that have both); where neither source has an open, the pick is voided instead of filled.
After the fix 9.7% of liquid bars have open = close and 0.26% have high = low, which is what a tick grid produces.
The daily refresh now also updates Yahoo's stock bars, so new sessions keep their opens.

The rules were **not** retuned (they were frozen before the out-of-sample run). The same backtest, rerun:

| Picks | Period | As first reported | Corrected |
|---|---|---|---|
| intraday | in-sample, 2022-06-01 to 2025-05-31 | 3,590 trades, 23.5% wins, -0.47R, profit factor 0.22 | 3,515 trades, 24.7% wins, -0.47R, profit factor 0.22 (75 voided: no open in the data) |
| intraday | out-of-sample, 2025-06-01 to 2026-11-24 | 1,790 trades, 26.7% wins, -0.34R, profit factor 0.32 | 1,791 trades, 27.9% wins, -0.33R, profit factor 0.34 (4 voided: no open in the data) |
| swing | in-sample, 2022-06-01 to 2025-05-31 | 1,851 trades, 31.9% wins, -0.38R, profit factor 0.46 | 1,984 trades, 30.9% wins, -0.40R, profit factor 0.45 (45 voided: no open in the data) |
| swing | out-of-sample, 2025-06-01 to 2026-11-24 | 892 trades, 33.3% wins, -0.36R, profit factor 0.51 | 897 trades, 33.9% wins, -0.35R, profit factor 0.53 (0 voided: no open in the data) |

The index figures do not use stock bars and did not move: the 80% range held both sides on 78.8% of in-sample sessions and 82.5% out-of-sample (359 sessions, one more than before); "follow the US night" was right on 57.5% of 515 sessions in-sample and 61.0% of 259 sessions out-of-sample.

Tiers, mean 10-session return, in-sample then out-of-sample: priority -0.71% then -0.34%; speculative -0.53% then +0.23%; wait -0.16% then +0.22%; defensive -0.60% then -1.04%.

**The verdict does not change:** both kinds of pick still fail every gate except the trade count. The in-sample
figures above replace the ones quoted earlier in this note; no expectancy moved by more than 0.02R. The
24 Nov brief was rebuilt on the corrected bars before the next open, with the same seven picks.
