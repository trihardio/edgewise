---
type: concept
status: draft
family: Classical
aliases: ['StochRSI', 'Stoch RSI', 'Chande Kroll StochRSI']
detector: 'edgewise.ta.library:stoch_rsi (DSL: stoch_rsi_k, stoch_rsi_d)'
tags: [concept, indicators, momentum, oscillator, measured]
source: claude
updated: 2026-11-25
---
# Stochastic RSI

## Definition
The stochastic formula applied to RSI instead of to price. It shows where today's RSI sits inside its own range of the
last `n` bars. Introduced by Tushar Chande and Stanley Kroll (1994) because RSI rarely reached its extreme levels, so
a faster, more sensitive oscillator was wanted. It is an oscillator of an oscillator, so it moves between 0 and 100
more often than RSI does.

## Objective detection rule
All values use only closed bars. Defaults match TradingView: RSI 14, Stoch 14, K 3, D 3.
- `r = rsi(close, rsi_n)` (Wilder smoothing, `edgewise.ta.indicators.rsi`).
- `raw = 100 * (r - lowest(r, stoch_n)) / (highest(r, stoch_n) - lowest(r, stoch_n))`. NaN when the RSI range is 0.
- `K = SMA(raw, k)`, `D = SMA(K, d)`.
- First valid bar with the defaults: K at bar index 29, D at 31 (RSI needs 14 bars, then 14 for the window, then
  the SMAs). Tested in `tests/test_stoch_rsi.py`.
- DSL: `stoch_rsi_k(close, 14, 14, 3, 3)` and `stoch_rsi_d(close, 14, 14, 3, 3)`; every argument after `x` is optional.
- Oversold turn: `crosses_above(stoch_rsi_k(close), 20)`. In an uptrend: `... and close > sma(close, 200)`.
  Overbought entry: `crosses_above(stoch_rsi_k(close), 80)`.

## Parameters
| Name | Default | Notes |
|---|---|---|
| rsi_n | 14 | Wilder's length |
| stoch_n | 14 | window of RSI used for the high and low |
| k | 3 | smoothing of the raw line (TradingView default 3, read on its help page) |
| d | 3 | signal line |
| levels | 20 / 80 | StockCharts uses 0.20 / 0.80 on a 0 to 1 scale; TradingView and this repo use 0 to 100 |

## Variants and where schools disagree
- Scale: the original and StockCharts use 0 to 1, TradingView 0 to 100. The repo uses 0 to 100.
- Smoothing: StockCharts' formula has no K/D smoothing (its page mentions an optional moving average);
  TradingView has K 3 and D 3 built in. Results differ, so match the platform before comparing signals.
- The oscillator reacts to the same moves as RSI but in a 14-bar window, so a long, calm drift still produces full
  0 to 100 swings. That is the intended sensitivity and also the source of noise.

## Relation to RSI, the stochastic and Williams %R
- RSI 30 is a rare state (2.5% to 4.8% of bars here). StochRSI below 20 is common (24% to 27% of bars). They are not
  the same event: only 11% to 14% of StochRSI-below-20 bars also have RSI below 30. Going the other way, 68% to 80% of
  RSI-below-30 bars have StochRSI below 20.
- Correlation (all valid bars, five groups): StochRSI with RSI 0.46 to 0.54; with slow %K 0.75 to 0.80; with Williams %R
  0.75 to 0.78. See [[Stochastic Oscillator]] for how %R relates to the stochastic (same line, sign flipped).
- Hence StochRSI is closer to the price stochastic than to RSI in its readings, though it is built from RSI.

## Not the same as "stochastic" in stochastic calculus
The word is borrowed from Lane's oscillator. The formula is deterministic: a rolling min and max of RSI. There is no
random process in it. For the calculus of random price paths see [[Stochastic Calculus for Trading]] and
[[Itô's Lemma]].

## Pitfalls
- Oversold is common, so the level alone is not a signal. 24% to 27% of bars have K below 20; only 12% to 15% of those
  are in an uptrend (close above the 200-bar average), so "dip in an uptrend" is the rarer subset.
- Flat RSI over the window gives 0/0: the function returns NaN. Constant-price stretches, halts and flat holiday bars
  produce it. Drop non-trading bars first (the study drops IDX zero-volume flat holiday rows).
- Seeding: the repo's RSI uses an exponential average seeded with the first value, not Wilder's simple-average seed.
  The difference fades after roughly 100 bars; do not compare values from the first 100 bars with another platform.
- The K line can jump from 0 to 100 within 2 or 3 bars, so threshold crosses repeat. A 20 cross is not a state change.
- Parameter freedom: 14/14/3/3 is a convention, not an optimum.

## Data required
Close prices at any timeframe. Needs at least `rsi_n + stoch_n + k - 2` bars for the first K value (29 by default).

## Evidence
Each item was read on the page named. Anything not read is marked `(unverified)`.
- Origin. StockCharts ChartSchool, "StochRSI": "In their 1994 book, The New Technical Trader, Chande and Kroll explain
  that RSI can oscillate between 80 and 20 for extended periods without reaching extreme levels ... Chande and Kroll
  developed StochRSI to increase sensitivity and generate more overbought/oversold signals." Formula on the same page:
  `(RSI - Lowest Low RSI) / (Highest High RSI - Lowest Low RSI)`; above .80 overbought, below .20 oversold; the page
  also says the indicator is "quite volatile". The book itself was not read, so Chande and Kroll's own rules and
  parameters are `(unverified)`.
- RSI itself: Wilder, 1978, "New Concepts in Technical Trading Systems" (named on the StockCharts RSI page). The same
  page says overbought and oversold readings for RSI "work best when prices move sideways within a range".
- TradingView's help page for Stochastic RSI lists the inputs RSI Length, Stochastic Length and K, with "3 is the
  default" for K. The defaults for the two lengths and for D were not visible in the text I could read `(unverified)`.
- Peer-reviewed evidence on StochRSI alone: none found. Nothing published that I could read tests StochRSI out of
  sample. General context: Park and Irwin (2007, Journal of Economic Surveys 21(4), 786-826): of 95 modern studies of
  technical trading, 56 positive, 20 negative, 19 mixed, with data snooping and costs flagged as open problems
  (abstract read). Chong and Ng (2008, Applied Economics Letters 15(14), 1111-1114): on 60 years of London FT30 data, RSI
  and MACD rules "can generate returns higher than the buy-and-hold strategy in most cases" (abstract read; full text is
  paywalled, so the costs and sample design are `(unverified)`). That paper covers RSI, not StochRSI.
- Vendor claim to test: StockCharts presents StochRSI as giving more signals. This study tests whether more signals
  means better ones.

## Measured on Edgewise data (2026-11-25)
Script `scripts/learn_stochastic.py`; numbers in `vault/10-Strategies/assets/concepts/learn-stochastic.json`.

**Data and method.** Binance via ccxt: BTC, ETH, SOL on 1h, 4h and 1d from 2021-01-01. Yahoo daily from 2018-01-01: 20
LQ45 names (BBCA BBRI BMRI BBNI TLKM ASII UNVR ICBP INDF KLBF ADRO ANTM PTBA CPIN INCO MDKA ITMG UNTR PGAS EXCL) and 20
Nasdaq-100 names (AAPL MSFT NVDA AMZN GOOGL META TSLA AMD AVGO NFLX COST ADBE CSCO PEP INTC QCOM TXN AMGN HON INTU).
Data ends 2026-11-23. Signal on a closed bar, entry at the next open, forward return from that open over 5, 10 and 20
bars. First 70% of each group's calendar span is in-sample (IS), the rest out-of-sample (OOS); windows that cross the
split are dropped. Splits: crypto 2025-02-15/16, IDX and Nasdaq 2024-03-23. Baseline: every bar of the same group,
period and horizon with all indicators valid (regime-matched for the trend tests). Event entries are at least `h` bars
apart per asset. CIs are 95% block bootstraps over calendar months (assets pooled, 2000 resamples). Verdict rule, fixed
before looking: supports = OOS win-rate difference CI above 0, OOS mean difference above 0 and IS difference above 0;
no edge = CI covers 0 with half-width of 5 points or less, or CI below 0; otherwise inconclusive. Levels 20 and 80 were
declared in the hypotheses; 10 and 30 are sensitivity only. The hold N of H6 is chosen on IS and shown unchanged on OOS.

**Bar sanity.** Binance crypto: 6 flat zero-volume 1h bars in 154,974 (in 2021 and 2023, dropped), no zero opens. Nasdaq: none. IDX
Yahoo daily: 776 flat zero-volume rows in 43,591 (1.8%; 507 in 2018, 256 in 2019, 13 in 2020). They are holiday fills
carrying the last close (e.g. 2018-01-01, 2018-02-16, 2018-03-30), and were dropped before computing any indicator. After the drop no name exceeded 3% bad bars, so none was excluded. IDX 1h was not used (known zero-volume
opening bars).

**Survivorship.** IDX and Nasdaq names are today's index members, so the stock results lean upward. Yahoo prices are
adjusted. Horizons overlap, hence the thinning and the month bootstrap; assets within a market move together.

**Variants tried (all reported in the JSON):** 12 event definitions (H1 at levels 10, 20, 30; H2 above and below the
200-bar average; H3; H4; five H5 states) x 3 horizons x 5 groups = 180 cells, plus 30 H5 comparisons and 15 H6
simulations (3 holds x 5 groups). About 4 to 5 of the 180 cells would pass the "supports" rule by chance.

| Hypothesis | Result (10-bar win rate minus baseline, OOS, with 95% CI) | Verdict |
|---|---|---|
| H1 StochRSI K crosses up through 20 | crypto 1h +1.2 (-1.0, +3.2); 4h +3.4 (-3.2, +9.1); 1d -8.9 (-21.1, +2.8); IDX -4.1 (-8.6, +0.6); Nasdaq -0.8 (-5.6, +3.6). IS: -2.0, -0.2, -5.4, -0.9, -2.2 | no edge (crypto 1h, IDX, Nasdaq), inconclusive (4h, 1d: small n) |
| H2 same, close above 200-bar average | crypto 1h +1.5 (-1.9, +4.7); 4h +1.6 (-7.9, +10.9); 1d -0.1 (-21.7, +17.7); IDX -4.5 (-11.5, +2.2); Nasdaq -0.1 (-6.0, +6.0). IS: -2.9, -2.8, -8.3, -1.1, -1.9 | no edge / inconclusive. Below the average: +1.1, +4.2, -14.4, -2.7, -1.9 (all cover 0) |
| H3 slow %K crosses above %D below 20 | +0.7, +5.9, -12.6, +0.7, +2.5 (all cover 0). One cell passes (crypto 4h, 20 bars: OOS +9.6, IS +1.4) | no edge / inconclusive |
| H4 K crosses up through 80 in an uptrend | -2.6 (-6.4, +1.0); -0.9; +12.7 (-10.6, +45.3); -3.4 (-9.1, +2.6); -1.8 (-6.8, +3.8) | no edge: neither continuation nor reversal separates from baseline |
| H5 StochRSI adds to RSI(14) below 30 | 10-bar OOS difference of (RSI<30 and K<20) minus (RSI<30): crypto 1h -3.9 (-6.6, -1.4); 4h -0.4; 1d -16.7 (n 19); IDX -0.7 (-6.0, +3.8); Nasdaq +0.1 (-7.1, +5.6) | supports the vault claim: nothing added; power is low (n 19 to 124 OOS) |
| H6 trade rule | see below | no edge over a plain uptrend entry |

Overall verdict counts for the 180 cells: supports 7, no edge 50, inconclusive 123. None of the seven is the declared StochRSI cross at 20. Four are RSI(14) below 30 with or without StochRSI below
20 (crypto 1h at 5 bars, OOS +4.5 points, CI +1.0 to +8.6; IDX at 10 bars, OOS +19.6 points, mean +2.9% over 10 bars
versus +0.1% for all bars, but IS only +3.4 with CI -4.1 to +11.3). One is slow %K below 20 on crypto 4h at 5 bars, one
is H3 on crypto 4h at 20 bars, one is the level-10 sensitivity cross (H1_10) on crypto 4h at 10 bars. The IDX RSI<30 effect rests on 128 OOS entries over 29 months (top two months hold 26% of them) and is not
repeated on the other markets (Nasdaq OOS +12.1 with IS -4.0; crypto 4h and 1d negative OOS), so I treat it as a
lead to re-test, not as an edge.

**H5, redundancy.** Base rates of the oversold states: StochRSI<20 in 24% to 27% of bars, slow %K<20 in 13% to 20%,
RSI<30 in 2.5% to 4.8%. P(RSI<30 given StochRSI<20) is 11% to 14%; P(StochRSI<20 given RSI<30) is 68% to 80%; lift over
chance about 2.8 to 3.4. So RSI<30 is nearly always inside StochRSI<20, and adding StochRSI to it removes 20% to 32% of
the RSI<30 events without improving them. The remaining RSI<30 events where StochRSI is not below 20 are no worse
either (differences cover 0 everywhere except tiny n). The claim in `Indicators.md` that same-family oscillators add no
confluence when stacked is consistent with these numbers. It is a statement about forward win rate, not about
correlation: StochRSI correlates only 0.46 to 0.54 with RSI itself.

**H6, trade rule with costs.** Entry at the next open after the H2 signal; stop 1.5 x ATR(14) below entry (gap-aware, fills
at the open if it gaps through); exit at the close of bar N otherwise; one position per asset. Costs from
`config/markets.yaml`: crypto 0.10% taker fee per side plus 2 bps slippage (BTC, ETH) or 10 bps (SOL, treated as an
alt); Nasdaq 2 bps slippage, zero fee (the config's fee is a placeholder); IDX 0.15% buy and 0.25% sell plus one tick of
slippage per side (lot size does not change per-share expectancy and was not modelled). N in {5, 10, 20} chosen on IS.
Expectancy is net, in R (1R = 1.5 ATR). The comparison row applies the same rule at every bar above the 200-bar average.

| Group (N chosen on IS) | IS: n, win, avg win, avg loss, exp R | OOS: n, win, avg win, avg loss, exp R (95% CI) | Uptrend-any-bar OOS exp R |
|---|---|---|---|
| crypto 1h (N=10) | 2196, 35.4%, +1.29, -0.98, -0.173 | 795, 32.6%, +1.38, -0.99, -0.219 (-0.32, -0.10) | -0.233 |
| crypto 4h (N=20) | 377, 35.3%, +2.08, -1.03, +0.065 | 150, 38.0%, +1.82, -1.07, +0.031 (-0.43, +0.35) | +0.101 |
| crypto 1d (N=20) | 68, 33.8%, +3.46, -0.98, +0.521 | 19, 21.1%, +1.24, -1.01, -0.536 (-1.14, -0.14) | -0.209 |
| IDX 1d (N=20) | 447, 31.8%, +1.79, -1.18, -0.237 | 182, 25.3%, +2.01, -1.21, -0.400 (-0.71, -0.13) | -0.295 |
| Nasdaq 1d (N=20) | 542, 38.4%, +2.21, -1.06, +0.199 | 252, 38.9%, +2.51, -1.04, +0.340 (+0.10, +0.56) | +0.180 |

Read it this way. Crypto 1h and IDX lose money net; their gross expectancy is about zero (crypto 1h +0.06 R at N=10,
IDX -0.16 R at N=20 OOS), so costs and stops decide the sign. Nasdaq is positive, but buying any uptrend bar with the same
exit does about as well (OOS difference +0.16 R, CI -0.08 to +0.38), and the sample is today's index members in a bull
market. Average net trade is +0.73% IS and +1.21% OOS for Nasdaq at N=20 and about 0% for crypto 4h: far below Rassam's
swing target of 10% to 15% per trade. Crypto 1d has n of 19 OOS and says nothing.

**What I could not test.** Short side (stocks are long only here; crypto shorts not run). Intraday IDX (Yahoo 1h has zero
volume opening bars). Parameter sweeps of RSI, stoch and smoothing lengths (variant count kept small on purpose). Order
book or funding costs for crypto. Lot rounding for IDX. Any survivorship-free universe.

## Used by
- Not used by a strategy yet. A StochRSI strategy would need a different edge to build on: the cross alone is not one.
- Related: [[Stochastic Oscillator]], [[RSI]], [[Mean Reversion Extremes]], [[MACD]], [[Indicators]].
