---
type: concept
status: draft
family: ICT
aliases: ['Liquidity Grab', 'Stop Run', 'Judas Swing', 'Sweep and Reclaim']
detector: edgewise.ta.structure:sweep_low / sweep_high (DSL sweep_low(n), sweep_high(n)); equal_lows / equal_highs
tags: [concept, ict, smc]
source: claude
updated: 2026-11-24
---
# Liquidity Sweep

## Definition
Price trades through a level where stops rest (a swing extreme, equal highs/lows, prior day high/low), then closes back
on the original side. The wick takes the resting orders; the close shows the break was not accepted. Read as a
failed break, so the trade is the fade back into the range.

## Objective detection rule
Using the project's causal swing (`swing_low(n)`: pivot with n bars each side, known n bars after it forms):
- Sell-side sweep (long setup), bar t: `low[t] < SL[t-1]` and `close[t] > SL[t-1]`, SL = last confirmed swing low. DSL `sweep_low(n)`.
- Buy-side sweep (short setup): `high[t] > SH[t-1]` and `close[t] < SH[t-1]`. DSL `sweep_high(n)`.
- Level variants with no DSL function yet, written as expressions: prior day low `low < pdl() and close > pdl()`;
  equal lows `equal_lows(n,tol)` then the same wick-and-close test.
- Entry at the next bar's open (the engine fills there). "Within k bars": `highest(sweep_low(3), k) > 0`.

## Parameters
| Name | Default | Notes |
|---|---|---|
| n (swing bars each side) | 3 | larger n = fewer, more significant levels |
| k (bars the signal stays valid) | 8 | project strategies used 8 |
| min wick depth | 0 (not coded) | candidate: wick beyond level >= 0.1 x ATR(14), to skip tick-through noise |

## Variants and where schools disagree
ICT: sweep of a session or daily high/low, expecting a reversal to the opposite side of the range. SMC: inducement then
sweep of an internal swing. Some require the reclaim within 1 bar (this definition), others allow 2-3 bars.

## Pitfalls
- A swing is only known n bars later; using the pivot bar itself is lookahead. The DSL shifts it, so use the DSL.
- In a strong trend a sweep is a continuation pause, not a reversal: filter by regime (ADX, HTF trend).
- Fees: BTC round trip is about 0.24% at spot taker fees plus 2 bps slippage (`config/markets.yaml`), so a target
  nearer than about 1 x ATR on 15m loses most of its edge to costs.

## Measured
Not measured in isolation. As a rule inside strategies on BINANCE:BTCUSDT, every sweep strategy so far graded D or F
(see [[Strategy Grades]]); best sweep result: ICT Silver Bullet v2 (tuned) 15m, out-of-sample 54.8% win on 31 trades,
expectancy +0.05R, full-sample expectancy -0.12R.

## Data required
OHLC bars, any timeframe.

## Used by
- [[ICT Sweep CISD POI]], [[ICT Silver Bullet]]

## 2026-12-05 evidence review: stop clustering, stop hunting and cascades

### Definition
Three different claims travel under the name "stop hunt":
- **Stop clustering:** resting stop orders pile up at predictable prices (round numbers, recent highs and lows).
- **Cascade:** triggered stops push price through more stops, so the move feeds itself.
- **Hunting:** someone pushes price to a level on purpose to trigger the stops. No study found tests intent. The first two have data.

### What the evidence says
- **Osler (2003)**, "Currency orders and exchange rate dynamics: an explanation for the predictive success of technical analysis",
  *Journal of Finance* 58(5), 1791-1819. First data on individual currency stop-loss and take-profit orders. Take-profit orders cluster
  strongly at round numbers. Stop-loss orders cluster just beyond round numbers. The author uses this to explain two technical-analysis
  claims: trends reverse at support and resistance, and trends run fast after rates cross them. The working paper (NY Fed Staff Report
  125) describes almost 9,700 orders at one large dealing bank, 1 September 1999 to 11 April 2000. One bank, FX, seven months.
- **Osler (2005)**, "Stop-loss orders and price cascades in currency markets", *Journal of International Money and Finance* (volume and pages
  not verified; findings read from the 2002 NY Fed Staff Report 150 summary). After rates reach stop-loss levels the move is larger and lasts longer
  than after take-profit levels, which should not cascade. Most results are significant over hours, not over days.
- **Equities, round numbers.** Donaldson and Kim (1993), *Journal of Financial and Quantitative Analysis* 28(3), 313-330, report support and
  resistance at multiples of 100 in the Dow Jones index. Later work finds the effect weakened or gone (Dorfleitner and Klein 2009, as
  cited in an Erasmus University thesis) and finds no consistent barriers on individual stocks near round numbers in three developed markets
  (second-hand). Clustering of prices on round values is a different thing from a barrier. I found no IDX study.
- **Flash crash 2010.** Early statements said stop-loss market orders may have worsened the fall. The joint SEC and CFTC staff report
  (2010-10-01) blamed an automated sale of E-mini futures, and CME's stop logic limited cascading stops. It is not evidence of hunting.
- **Crypto liquidation cascades.** These are forced margin closes, not stop orders. Preprints (not checked for peer review): Chitra and
  Thogiti, arXiv 2602.15182, replay Hyperliquid data of 10 October 2025 and report $2,103,111,431 of liquidations between 21:16 and 21:27 UTC;
  arXiv 2512.01112 counts 34,983 auto-deleveraging executions across 19,337 wallets and argues the queue over-used auto-deleveraging about 8x;
  Garcia Seuma, arXiv 2607.27070 (29 July 2026), studies seven perpetual-futures cascades and quotes about $19 billion of positions closed across
  about 1.6 million accounts (citing Marshall 2025), and reports that early-warning signals differ from event to event. See [[Liquidation Heatmap]].
- **Does a stop beyond the obvious level help?** No study found. Osler implies the obvious spot is crowded: stops sit just beyond round
  numbers, so a stop a few ticks beyond a round number sits inside the cluster. She does not test an alternative placement. Edgewise's
  own crypto tests of stops beyond equal highs and lows did worse than the plain version after costs (owner's brief; see
  [[Decision Log]] D-136 for sniper limits and smaller stops).

### Objective rule a backtest could code
A **placebo test**, because any level looks "hunted" in hindsight:
1. For each stop-out, mark whether the low pierced a prior confirmed swing low or a round level by at most x ATR before closing back above
   the stop within y sessions (x = 0.25 to 0.5, y = 1 to 3).
2. Draw placebo stop levels at the same distance below entry at random levels that are not swings or round numbers. Compare the
   share of stop-outs that reverse within y sessions. A difference larger than the placebo spread is evidence of structure.
3. Test "stop just beyond the level" against "stop at k x ATR" on identical entries, same risk per trade, costs in.
4. Round-level feature: distance of the stop to the nearest round price in ticks (IDX) or in percent (crypto).
No lookahead: swing lows used must be confirmed (n bars after the pivot).

### Pitfalls
- No order-book or order-flow data on stops exists in our data, so Osler's test (reversal after actual stop versus take-profit orders)
  cannot be copied. Only price patterns around levels can be tested.
- Reversal after a pierce is the base rate for noisy prices; compare against placebo levels.
- IDX has no exchange stop order. Stops are held by brokers (see [[IDX]]), so clusters are not visible in the order book.

### What this means for Edgewise
The evidence for stop clustering is real but narrow (FX, one bank, 1999 to 2000). It does not show that stop-outs on IDX daily bars are hunts,
and the measured data say most are not (28% to 40% of stop-outs close back above the entry within 20 sessions, only 13% to 27% reach +1R).
The crypto cascade papers describe forced liquidations, which a sniper or wider stop did not turn into an edge. The placebo test above is
the way to settle "was I hunted" for a specific rule.

### Sources
- Osler 2003: https://ideas.repec.org/a/bla/jfinan/v58y2003i5p1791-1819.html (abstract read) ; working paper https://www.newyorkfed.org/research/staff_reports/sr125 (details via search summary; the PDF text could not be parsed)
- Osler 2005 / Staff Report 150: https://www.newyorkfed.org/research/staff_reports/sr150 (via search summary)
- Donaldson and Kim 1993: https://ideas.repec.org/a/cup/jfinqa/v28y1993i03p313-330_00.html ; thesis summary https://thesis.eur.nl/pub/9479/9479-Li.pdf (via search summary)
- SEC and CFTC, flash crash staff report: https://www.sec.gov/files/marketevents-report.pdf (via search summary)
- Chitra and Thogiti: https://arxiv.org/abs/2602.15182 ; https://arxiv.org/abs/2512.01112 ; Garcia Seuma: https://arxiv.org/abs/2607.27070 (abstract pages read 2026-12-05; numbers via search summary)
