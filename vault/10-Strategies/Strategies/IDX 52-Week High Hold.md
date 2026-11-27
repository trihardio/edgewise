---
type: strategy
status: backtesting
market: idx
symbols: [IDX:BBCA, IDX:BBRI, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1d
yaml: strategies/idx-52w-high-hold.yaml
tags: [strategy, momentum, idx]
source: claude
updated: 2026-11-25
---
# IDX 52-Week High Hold

Built 2026-11-25 because Rassam asked for market-specific strategies (IDX, NASDAQ, crypto) in the Strategy Tester. Concepts: [[Volatility Estimators]], [[Quant]].
Strategy Tester: grouped under IDX stocks. Run it from the IDX stocks tab.

## Hypothesis
Stocks near their 52-week high keep outperforming. The anchor is the 52-week high itself, not past returns (George and
Hwang, 2004, Journal of Finance, "The 52-Week High and Momentum Investing"). Traders anchor on the old high, so a close
above it still has room to run. The rule holds the winner until the 100-day average breaks.

## Market fit
IDX only. The vault measured 5–40 session breakouts with a volume spike losing after IDX costs
([[2026-11-24 IDX Brief day-by-day]]). This variant differs in three ways. The anchor is a full year (250 sessions). The
hold lasts until the 100-day average breaks, up to 60 sessions. A calm-ATR filter replaces the volume spike. Low turnover
is the point: an IDX round trip costs about 1.3%.

## Rules (signal on bar close, fill at next open)
- Long: close above `prev(highest(close,250),1)` (yesterday's 250-session closing high), `ma50 > ma200`, and
  `pct_rank(atr_pct,250) < 67` (ATR not in the top third of its past year).
- Score only (does not gate): volume above 1.2x the 20-day average.
- Exit: close below the 100-day average, 3 ATR(14) stop, or a 60-session time stop. Long only.
- Tunable: exit average (50–100), `atr_rank_max` (50–70).

## Result
Strategy Tester, IDX stocks tab, swing mode. LQ45 (45 stocks, today's members), daily bars from 2018-01-01, long only.
Out-of-sample is the last 30% of bars. Measured 2026-11-25. Costs: buy 0.15%, sell 0.25%, plus 10 bps slippage. Tick size
is not modelled. The vault measured a real round trip at about 1.3% including one tick each way, so these results lean
optimistic.

| Sample | Trades | Exp R | PF | Win % | Median stock exp R |
|---|---|---|---|---|---|
| In-sample (all stocks pooled) | 173 | n/a | n/a | n/a | +0.03 |
| Out-of-sample (pooled) | 80 | +0.254 | 1.40 | 35.0 | -0.305 |

45 stocks tested. 38 had out-of-sample trades. 17 of those 38 were positive. Best stocks: DEWA (3 trades, +4.11R) and
HRTA (3 trades, +2.07R). Gates: 0.15R, PF 1.3, and 100 trades.

Report: [[2026-11-24 IDX 52-Week High Hold IDX LQ45 swing]].

## Lesson
The best IDX result so far, but not robust. The pooled number is carried by a few outliers, and the median stock loses.
80 out-of-sample trades is under the 100-trade gate. It is not an edge yet.

## Next
Rerun after tick size is modelled. Test it on a wider liquid universe. Check how much DEWA and HRTA alone contribute to the
pooled number.

## v2: +15% take-profit (2026-11-25)
`strategies/idx-52w-high-hold-v2.yaml`. Same entry as v1: a close above yesterday's 250-session closing high,
`ma50 > ma200`, and `pct_rank(atr_pct,250) < 67`. Same exits as v1 too: close below the 100-day average, 3 ATR(14) stop,
60-session time stop. The one change is `target: percent 15`, so a winner that runs far enough banks +15%.

Why: Rassam's swing minimum is 10-15% a trade. v2 is meant for All IDX in the tester, where more stocks can move 15% in
60 sessions than in LQ45. The v1 result above (LQ45, +0.254R out-of-sample, carried by a few stocks) is not v2's result.
A +15% cap will cut the few big winners that carried v1, so compare the two on the same universe.

Tested 2026-11-25 on All IDX (831 stocks, swing, daily from 2018), with v1 on the same universe for comparison:

| Run | OOS trades | OOS exp | PF | Win % | Avg trade (net) | Avg winner | Trades ≥ 10% |
|---|---|---|---|---|---|---|---|
| v1 (no target) | 1,111 | +1.11R | 2.49 | 28.3 | +12.4% | +77.0% | 21.2% |
| v2 (+15% target) | 2,086 | +0.21R | 1.41 | 54.5 | +2.2% | +15.9% | 53.5% |

- v1 lives on a few huge winners: 69 trades that more than doubled (MORA +1,814%, LUCY, BLUE, PGUN) hold more R than
  the whole pool, the median stock lost 0.69R, and by entry year it swings from +2.58R (2025) to -0.37R (2026).
- v2 is steady: +0.17R to +0.22R in every entry year 2019-2024, +0.37R in 2025, -0.09R in 2026 so far; in-sample
  +0.22R against +0.21R out of sample; liquid stocks only (≥ Rp 5 bn a day): 582 trades, +0.215R.
- Data checks: entries that opened locked at the upper limit (28) and trades spanning an impossible >35% day (2) do
  not change it (+0.197R without them).
- **Tick size eats most of it.** Adding one IDX tick each way (estimate; the batch charges 10 bps): +0.05R overall,
  -0.03R under Rp200 (2 ticks = 3.6% of price), +0.06R to +0.10R at Rp200 and above. Below the 0.15R gate.
- Next: add `close >= 200` (a minimum price) and re-test once the engine models IDX ticks. Reports:
  [[2026-11-24 IDX 52-Week High Hold v2 IDX All IDX swing]], [[2026-11-24 IDX 52-Week High Hold IDX All IDX swing]].

## v3: trailing chandelier exit (2026-11-25)
`strategies/idx-52w-high-hold-v3.yaml`. Built on v1 (no target), not v2. One change: also sell at the next open
when the close is more than 3 ATR(22) below the highest close of the last 22 sessions (LeBeau chandelier, textbook
22 / 3, not tuned). The 100-day exit, 3 ATR(14) stop and 60-session cap stay.

Why: v1 on All IDX with the junk filter off (job ae8eb0350984) lost 59.9% pooled drawdown (gate 25%). 674 of 1,112 OOS
trades were stopped out at about -1.1R, and about 200 of those had first been +1R or more.

Same universe, filter and dates (All IDX, filter none, swing, from 2018; job b0b8f8c36345):

| Run | OOS trades | Exp R | PF | Win % | Max DD | Longest losing streak | Avg winner | 2x costs | Liquid-only exp |
|---|---|---|---|---|---|---|---|---|---|
| v1 | 1,112 | +1.11 | 2.48 | 28.3 | 59.9% | 52 | +76.8% | 0.99R | +1.33R |
| v3 | 1,214 | +1.10 | 2.81 | 35.1 | 39.6% | 22 | +55.4% | 0.89R | +0.94R |

- Stop-outs fell from 674 to 476. The trailing exit (630 trades) averages +2.17R.
- 2026 entries are still negative (-0.12R, was -0.43R). The drawdown sits in the 2026 cluster.
- Still fails max drawdown (39.6% vs 25%) and Rassam's targets for drawdown (≤20%) and losing streak (≤10).
- On liquid stocks (≥ Rp 5 bn a day) v3 is worse than v1 (+0.94R vs +1.33R): the trail cuts big liquid winners.
- Chosen after seeing v1's OOS (third OOS look across v1-v3): a candidate, not a result. Tick size is still not modelled.
- Next: a market-regime filter (IHSG above its 200-day). The DSL has no index series yet, so it needs a new function.
  Report: [[2026-11-25 IDX 52-Week High Hold v3 IDX All IDX swing]].

## v4 tried and not kept (2026-11-26, D-072)
One change from the strategy's own idea: buy only the first new one-year high after 20 sessions without one (a base).
Rule set before the test: keep v4 only if it is better in-sample. LQ45, daily, costs in:

| Version | In-sample trades | In-sample expectancy | Out-of-sample trades | Out-of-sample expectancy | Stocks positive |
|---|---|---|---|---|---|
| v3 | 179 | +0.22R | 88 | +0.18R | 18 of 38 |
| v4 | 138 | +0.14R | 66 | +0.24R | 16 of 34 |

v4 was worse in-sample, so it is rejected (`strategies/idx-52w-high-hold-v4.yaml`, status rejected). Its better
out-of-sample number is not a reason to keep it: choosing on the out-of-sample period would turn it into in-sample.
v3 stays the current version: positive out of sample on LQ45, 5 of 6 gates, short of the 100-trade gate (88).

## v5 tried and not kept (2026-11-26)
Asked: less drawdown and no -30% losers, judged on All IDX (swing). Base v4 on All IDX (job 041dd90441f6, a re-run that
matched 6f5800824155): 423 OOS trades, +0.41R, PF 1.65, drawdown 27.9% (gate 25%), 5 of 6 gates. Stop-outs average
-12.7% (170 trades), gaps through the stop -18.9% (18); trades held 1-5 sessions -0.99R (103), 2026 entries -0.26R (150).

| Version | Change | OOS trades | Expectancy | PF | Drawdown | Gates | Job |
|---|---|---|---|---|---|---|---|
| v4 | (base) | 423 | +0.41R | 1.65 | 27.9% | 5/6 | 041dd90441f6 |
| v5a | 20-day value ≥ Rp 5 bn + stop capped at 10% | 238 | +0.22R | n/a | 29.4% | 5/6 | 719f5f0ef0fa |
| v5 | 20-day value ≥ Rp 5 bn only | 236 | +0.17R | 1.26 | 30.7% | 4/6 | 3b7649ec9ab7 |

What we learned:
- The batch report's "liquid only (≥ 5 bn)" line (+0.62R) is not a tradeable filter: a causal 20-day value filter at
  entry gives +0.17R. Do not build filters from that summary line.
- Capping the stop at 10% raised the share of trades stopped within 5 sessions (24% → 31%): the early losers fail on
  direction, not on stop width. Smaller % losses need a different entry, not a tighter stop.
- The drawdown lives in the 2026 entry cluster. The next real test is a market-regime filter (IHSG above its 200-day),
  which needs a new DSL function for an index series. `strategies/idx-52w-high-hold-v5.yaml` = status rejected.
- Two OOS looks on All IDX in this round: selection bias applies to anything chosen from them.

## v6: back to v4, skip entries with ATR above 6% of price (2026-11-26)
`strategies/idx-52w-high-hold-v6.yaml`. Built on v4, not v5. v5 archived (Save: replace;
`data/cache/strategy-trash/idx-52w-high-hold-v5-20261126-034512.yaml`).

Why v5 failed: the batch's value bucket is each stock's median value traded over its last 60 sessions
(`src/edgewise/backtest/batch.py:215`), not at entry. Filtering on value at entry dropped small caps that later became
liquid by rallying: exit-rule trades +13.99% → +6.75% average, 21-60 session holds +1.64R → +0.72R.

One change: `atr_pct <= 6`. In v4's OOS trades all 26 losses worse than -20% had a 3-ATR stop 17-28% below entry;
7 of 43 winners above +40% did too. Same universe, mode and dates, all re-run 2026-11-26:

| Version | OOS trades | Exp R | PF | Win % | Drawdown | Avg winner | Losses < -20% | Worst | Gates | Job |
|---|---|---|---|---|---|---|---|---|---|---|
| v4 | 423 | +0.41 | 1.65 | 31.7 | 27.9% | +39.3% | 26 | -30.8% | 5/6 | 6bc7d5b6f0d4 |
| v5 | 236 | +0.17 | 1.26 | 30.6 | 30.7% | +32.7% | n/a | n/a | 4/6 | 7e71593026de |
| v6 | 354 | +0.49 | 1.78 | 32.2 | 22.6% | +37.8% | 3 | -24.5% | 6/6 | 9e72a3c8a265 |

What we learned:
- Big % losses come from where the stop sits, not from bad entries: cap the volatility at entry, not the stop.
- 2026 entries are still negative (-0.21R, 120 trades); 2025 carries the pool (+1.22R, 152). Median stock -0.55R.
- Third OOS look on All IDX in this round: a candidate, not a result. Status: forward test pending. Tick size not modelled.

## v7 and v8: only stocks up more than 26.9% over a year (2026-11-27, D-084)
Each is its parent plus ONE rule, `roc(close, 252) > 26.9`: v7 = v6 + the rule, v8 = v4 + the rule. The threshold is the
in-sample tercile cut of the parent's trades ([[2026-11-27 Quant anomalies on IDX]]: the 12-month return was the one
anomaly that raised out-of-sample expectancy in all five trend strategies as a filter). Real All IDX batches, junk
filter on, demo account Rp 100M under `config/risk.yaml`:

| Version | Job | OOS trades | OOS expectancy | Gates | Demo return | Demo drawdown | Grade (score) |
|---|---|---|---|---|---|---|---|
| v4 (parent) | 6bc7d5b6f0d4 | 423 | +0.41R | 5 of 6 | +122.2% | 10.5% | C (68.8) |
| **v8** | d6f58457edb3 | 305 | +0.57R | 6 of 6 | **+156.3%** | 9.8% | C (83.2) |
| v6 (parent) | b656c0efbe8d | 354 | +0.49R | 6 of 6 | +98.2% | 10.7% | C (77.9) |
| **v7** | 75f414553e53 | 244 | +0.69R | 6 of 6 | **+144.6%** | 9.1% | C (86.8) |

v4 and v6 are archived in the Tester (restorable). Both stay C: about 37% of the traded stocks end positive (80 of
216 on v8), under the grade's 50% line. Caveats: the filter was picked after looking at out-of-sample trades, so these
batches are a further out-of-sample look, not a clean test; a forward test decides. The demo account takes same-bar
entries in ticker order (noise of about 20-30%).

## Changelog
- 2026-11-26: branch [[IDX 52-Week High Hold Alt]] (2-of-3 confluence gate, aimed at a 55% win rate) was tested and
  rejected. 341 OOS trades, 32.0% win rate (v6 re-run b656c0efbe8d: 354, 32.2%). The gate filters almost nothing.
