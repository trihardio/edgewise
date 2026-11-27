---
type: concept
status: draft
family: Quant
aliases: ['DXY', 'Broad dollar index', 'USD/IDR', 'Rupiah', 'Dollar trend']
detector: edgewise.quant.macro:above_average (on DTWEXBGS, DX-Y.NYB or IDR=X)
tags: [concept, quant, macro, fx, idx]
source: claude
updated: 2026-11-25
---
# Dollar and Emerging Markets
## Definition
A strong dollar tightens financial conditions for borrowers outside the US. Emerging market firms and banks owe
dollars, so a stronger dollar raises their debt burden and pulls cross-border bank lending back. For Indonesian
stocks the direct channel is USD/IDR: a weak rupiah raises import costs and the rupiah value of dollar debt, and
foreign investors who sell rupiah assets add to it. DXY is a basket weighted to the euro. The Fed's broad dollar index
(`DTWEXBGS`) is trade-weighted and, as I recall, includes the Chinese yuan and Mexican peso (unverified), so it should track EM currencies better.
## Objective detection rule
- Dollar trend up: index close above its own 100-row simple average (`macro.above_average(series, 100)`).
- Broad dollar: FRED `DTWEXBGS`, shifted 7 days (the H.10 release is weekly). Alternative: Yahoo `DX-Y.NYB` (no lag).
- Rupiah weak: Yahoo `IDR=X` close above its 100-day average, after dropping rows outside 1000 to 30000 (bad ticks).
- Decision at the close of day t. Entry at the next open of the asset. Hold 28 calendar days.
## Parameters
| Name | Default | Notes |
|---|---|---|
| Average length | 100 rows | Set in the brief, not tuned |
| FRED lag, broad dollar | 7 days | Conservative |
| Horizon | 28 calendar days | |
## Variants and where schools disagree
DXY against the broad index. Trend against change. USD/IDR against the dollar index. Whether the IDX reaction runs
through the currency or through foreign flow (net foreign selling), which this note does not measure.
## Pitfalls
- US and Jakarta close at different times. A US close of day t is after the Jakarta close of day t, so the signal is
  used for the Jakarta open of day t+1, never for day t.
- Yahoo `IDR=X` has no volume and a few bad ticks (23 flat bars in total, filtered by range).
- Banks tested are four large banks that exist today (BBCA, BBRI, BMRI, BBNI), so the sample is biased upward (survivorship).
- Yahoo `^JKSE` bars are flat (open = high = low = close) on every day to 1994; the test starts 1996.
- BTC trades 7 days a week and the other assets 5. The horizon is in calendar days, so all are comparable.
## Evidence
- Bruno and Shin (2015), "Capital Flows and the Risk-Taking Channel of Monetary Policy", Journal of Monetary Economics
  71: 119-132. A US monetary tightening goes with lower cross-border bank flows, lower leverage at global banks and a
  stronger dollar. Checked against the RePEc summary and the BIS and NBER working paper listings, not the journal text.
- Avdjiev, Du, Koch and Shin (2019), "The Dollar, Bank Leverage, and Deviations from Covered Interest Parity", American
  Economic Review: Insights 1(2): 193-208. A stronger dollar goes with larger covered interest parity deviations and
  smaller cross-border dollar bank lending; the dollar acts as a gauge of risk-taking capacity. Checked against the
  RePEc abstract and BIS Working Paper 592 listing.
- Both are about banking flows and credit conditions over quarters, not a 4-week stock forecast.
## Measured on Edgewise data (2026-11-25)
Script: `scripts/learn_fundamentals.py`. 28-day non-overlapping samples. Difference of mean forward return, signal (dollar
above 100-day average, or USD/IDR above it) minus no signal, in percentage points with a 95% bootstrap interval.
IS is the first 70% of dates, OOS the rest. n is signal/not.

| Signal -> asset | IS n | IS diff | OOS n | OOS diff | Verdict |
|---|---|---|---|---|---|
| broad $ -> gold (from 2008) | 88/84 | -0.43 [-2.0, +1.2] | 45/28 | -0.68 [-3.1, +1.6] | no edge detected |
| broad $ -> BTC (from 2014) | 65/46 | -14.26 [-23.4, -5.2] | 25/22 | +0.94 [-6.6, +7.8] | no edge (IS did not hold) |
| broad $ -> ^JKSE (from 2006) | 87/98 | -0.32 [-1.9, +1.2] | 40/39 | -0.32 [-2.6, +2.0] | no edge detected |
| DXY -> gold | 84/88 | +0.39 [-1.2, +1.9] | 43/30 | -2.11 [-4.3, 0.0] | no edge detected |
| DXY -> BTC | 71/40 | -16.06 [-26.1, -6.4] | 23/24 | -1.26 [-8.9, +6.1] | no edge (IS did not hold) |
| DXY -> ^JKSE (from 1996) | 140/140 | -0.28 [-2.0, +1.5] | 65/55 | -1.01 [-2.8, +0.7] | no edge detected |
| USD/IDR -> ^JKSE | 120/106 | -1.36 [-2.8, 0.0] | 66/31 | -0.54 [-2.9, +1.8] | no edge detected |
| USD/IDR -> BBCA | 117/85 | -0.72 [-2.5, +1.1] | 61/28 | -1.19 [-4.2, +1.7] | no edge detected |
| USD/IDR -> BBRI | 118/89 | -1.88 [-4.4, +0.7] | 53/38 | -0.26 [-4.2, +4.1] | no edge detected |
| USD/IDR -> BMRI | 116/94 | -1.25 [-3.7, +1.3] | 56/36 | +0.01 [-3.2, +3.3] | no edge detected |
| USD/IDR -> BBNI | 120/86 | -1.22 [-4.5, +1.9] | 59/31 | +0.73 [-3.8, +4.9] | no edge detected |

Reading it. A weak rupiah has a negative IS sign on all five Indonesian assets (-0.72 to -1.88 pp) as theory says, but no
interval excludes zero, the OOS signs are mixed, and no result is large next to the 28-day noise (standard error 1 to 2 pp).
The BTC result is the one IS cell that is significant: BTC averaged +14.6% per 28 days when the dollar was below its
average, against +0.3% above it, mostly the 2015 to 2017 and 2020 to 2021 bull runs. It vanished OOS. A trend in a
bull market is not a dollar effect. Eleven cells tested for this hypothesis; one IS-significant result is about what
chance alone gives.
Regime today (snapshot 2026-11-25): broad dollar above its 100-day average.
## Swing trader versus quarters
For a swing trade, nothing here beats noise. For IDX over quarters, a weak rupiah is a risk-flag to check against
foreign flow and bank balance sheets (see [[IDX Stock Analysis Metrics]]), not a rule.
## Data required
FRED `DTWEXBGS`; Yahoo `DX-Y.NYB`, `IDR=X`, `^JKSE`, bank tickers with `.JK`; IDX daily bars only.
## Used by
- Regime context for the IDX and forex desk bots. No strategy uses it.
- Related: [[IDX]], [[Forex]], [[Real Yields and Gold]], [[Liquidity and Credit]].

## Connections (2026-11-27)
- **Levels vs changes:** DXY and USD/IDR are trending levels, so a regression on levels can be spurious. The rule here uses "above own 100-day average", a trend state. See [[Stationarity and Unit Roots]].
- **A crude regime:** the trend state is a two-state label. [[Regime Switching Models]] estimate such states from data instead of a fixed average (hypothesis, not built).
- **A trend rule on the dollar:** "above its 100-day average" is a time-series trend rule applied to a macro series. See [[Time-Series Momentum]].
- **Trials:** 11 cells were tested and one in-sample cell was significant, which chance alone gives. See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Use:** weather for IDX banks, gold and BTC desks, never a confluence on its own. Measured in this note: no edge in any of 11 cells, so it cannot back an entry. A weak rupiah is at most a risk flag to check against foreign flow (IDX).
