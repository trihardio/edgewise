---
type: strategy
status: retired
market: us
symbols: [NASDAQ:AAPL, NASDAQ:MSFT, NASDAQ:NVDA, NASDAQ:AMZN, NASDAQ:GOOGL]
timeframe: 1d
yaml: strategies/nasdaq-gap-drift.yaml
tags: [strategy, momentum, nasdaq]
source: claude
updated: 2026-11-25
---
# NASDAQ Gap Drift

**Retired on 2026-12-25 (round 22, D-247):** 2026-12-25 (round 22), do not trade: 3.9% a year with a 17.5% worst fall (419 trades, +0.23R), while just holding QQQ made 18.3%. Was: backtesting

Built 2026-11-25 because Rassam asked for market-specific strategies (IDX, NASDAQ, crypto) in the Strategy Tester. Concept: none yet. The closest map is [[Quant]].
Strategy Tester: grouped under US stocks. Run it from the NASDAQ stocks tab.

## Hypothesis
Prices keep moving in the direction of a news surprise for weeks. This is post-earnings-announcement drift (Bernard and
Thomas, 1989, Journal of Accounting Research). The DSL has no earnings calendar. So a big gap up on heavy volume that
holds into the close stands in for good news the market has not finished pricing.

## Market fit
NASDAQ only. News gaps in liquid US stocks trade freely. On IDX a big gap up often locks at the upper limit (ARA), so it
cannot be bought ([[2026-11-24 IDX Brief day-by-day]], item 5).

## Rules (signal on bar close, fill at next open)
- Signal day: open at least 4% above the prior close (`gap_pct > 4`), `rvol(20) > 3`, and close above the open (the gap
  held). Buy the next open, the day after the gap.
- Score only (does not gate): close above the 200-day average.
- Exit: stop under the gap day's low (that low minus 0.1 ATR(14)), or a 20-session time stop. No target. Long only.
- Stop caveat: if the next open gaps far above the gap day's close, the stop distance is measured from that close, so it
  is wider.
- Tunable: `gap_min` (3–6%), hold (10–30 sessions).

## Result
Strategy Tester, NASDAQ stocks tab, swing mode. Nasdaq-100 (101 rows, today's members, `config/universe/ndx100.csv`),
daily bars from 2018-01-01, long only, $10k account. Out-of-sample is the last 30% of bars. Measured 2026-11-25. Costs:
no commission (placeholder) plus 2 bps slippage. 99 stocks tested (HONA and SPCX had under 200 bars). Survivorship bias:
today's Nasdaq-100 are the winners, which flatters long strategies.

| Sample | Trades | Exp R | PF | Win % | Median stock exp R |
|---|---|---|---|---|---|
| In-sample (all stocks pooled) | 182 | n/a | n/a | n/a | +0.409 |
| Out-of-sample (pooled) | 56 | +0.458 | 2.07 | 55.4 | +0.621 |

37 stocks had out-of-sample trades. 25 of those 37 were positive. Gates: 0.15R, PF 1.3, and 100 trades.

Report: [[2026-11-24 NASDAQ Gap Drift NASDAQ Nasdaq-100 swing]].

## Lesson
The strongest of the six strategies, and consistent from in-sample to out-of-sample: the median stock is positive in both.
But 56 out-of-sample trades is under the 100-trade gate. The universe also flatters gap-up continuation most of all,
because today's Nasdaq-100 members are the stocks that kept rising. Not an edge yet.

## Next
Run it on the S&P 500 list and from an earlier start to reach 100 or more out-of-sample trades. Then forward test it.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m lemma concepts`).
- `strategies/nasdaq-gap-drift.yaml`: [[Time-Series Momentum]] · [[High-Volume Return Premium]]
