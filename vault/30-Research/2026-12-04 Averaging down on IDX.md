---
type: research
status: draft
market: idx
tags: [research, idx, execution, drawdown, sizing]
source: claude
updated: 2026-12-04
---
# Averaging down on IDX: hold, cut, add blind or add on confirmation (2026-12-04)
Question, from five staged average-down plans ([[Averaging Down]]): for a long already in drawdown, does adding pay,
and do the plans' three conditions (the stock reclaims a level on a daily close, the market is healthy, volume is at
least 1.2 × its 20-day average) make the add better? Event study on daily bars. A null result counts.

Code: `scripts/research/idx_avgdown_study.py` (rules fixed in `PARAMS` before any result, one pass, no tuning).
Output: `data/results/avgdown_study.txt` and `.json`. Run by a subagent; the headline and the breadth split were
re-counted on 2026-12-04 with a separate event loop and matched (1,495 events, -5.4% / -15.5% / 33% in 2018-2026;
424 against 425 events in 2009-2017).

## Verdict
- **No add rule beat buying other liquid stocks that day.** The added shares trailed the same-day market in all 27
  combinations of fall size, period and horizon for the blind add and for the add after a reclaim.
- **Adding buys break-even odds, not money.** At a 30% fall and 120 sessions, holding got back to break-even in 20% of
  cases; adding half the first stake blind raised that to 38-41%. The mean result of the whole position still fell in
  2018-2026 (-36.7% of the first stake held, -39.4% with the add) and the worst 5% of cases went from -77% to -109%.
- **The three conditions are not supported.** Reclaim: cannot tell. Healthy breadth: worse. Volume: cannot tell.
- **The plans' cancel rule is the part that helped:** with a 10% stop after the add, the add after a reclaim beat the
  blind add in 2018-2026 (+4.2 points, 90% interval 1.8 to 6.8). In 2009-2017 it did not (+0.7, -1.1 to 2.7). Part of
  the gap is selection, and those adds still made about nothing (+0.6% mean, 18.5% of them positive).
- This is not an edge and nothing here goes to a strategy. It sets the Average-Down Desk's default: no add unless the
  add passes as a new trade, and the cancel level is honoured.

## Design
- **Data.** Cached Yahoo daily bars, 2009-01-05 to 2026-11-27, 837 of today's 839 listed stocks (pump-reviewed names
  left out, two without cached bars skipped). Closes only: Yahoo's IDX open is a copy of the close on 82-95% of
  2009-2012 bars, so a decision on the close of day t fills at the next close with volume. Costs 0.3% a side.
- **Event.** Close at or under (1 - D) × the highest close of the stock's prior 60 sessions, first day under it; liquid
  (20-session mean value at least Rp 5bn) and at least Rp 50. D = 20%, 30%, 40%. A stock re-arms 60 sessions later.
  The holder owns one unit bought at that 60-session high. Events: 3,573 / 1,954 / 1,103.
- **Policies.** HOLD. CUT (sell at the next close). ADD blind (half the first stake at the next close). ADD R1 (same
  add after the first close above the stock's 20-session average within 40 sessions). R2 = R1 with trigger-day volume
  at least 1.2 × its 20-session mean. R3 = R1 with breadth (`above50`) at least 0.40. R4 = all three.
- **Exits.** X0 hold to the horizon. X1 a close more than 10% under the add's fill (or under the event close before
  an add) sells everything at the next close. Horizons 60, 120 and 250 sessions.
- **Controls.** (b) every other liquid stock bought at the same fill close and sold at the same horizon close. (a) the
  same stocks on random liquid days; the version written into the design dropped the 60 sessions before each event,
  which uses the future and came out 12 points too high, so only the causal version is used.
- **Splits.** 2018-2026 (the design period) and 2009-2017, by event date. Month-clustered bootstrap, 90% interval.

## Results at a 30% fall, 120 sessions
Added shares: mean / median / share positive, net %.

| | 2018-2026 (1,495 events, 101 months, 505 stocks) | 2009-2017 (425 events, 88 months, 152 stocks) |
|---|---|---|
| ADD blind | -5.4 / -15.5 / 33% | +4.5 / +1.6 / 52% |
| ADD R1 (reclaim) | -4.2 / -14.6 / 32% | +2.8 / -0.6 / 48% |
| ADD R2 (+ volume) | -2.6 / -15.7 / 31% | +1.7 / -1.6 / 46% |
| ADD R3 (+ breadth) | -6.7 / -16.5 / 30% | +0.5 / -4.8 / 47% |
| ADD R4 (all three) | -7.6 / -17.4 / 29% | +1.5 / -5.6 / 45% |
| Against the same-day market, blind / R1 / R2 / R3 / R4 | -5.3 / -3.6 / -2.6 / -8.3 / -9.2 | -4.6 / -3.8 / -3.9 / -7.4 / -5.5 |
| Same stocks, random liquid days (causal control) | -2.5 / -16.3 / 31% | +0.9 / -7.9 / 39% |

Whole position, % of the first stake (mean), and the share that got back to break-even:

| | 2018-2026 | 2009-2017 |
|---|---|---|
| HOLD | -36.7, 20% | -28.9, 21% |
| CUT | -33.5 | -32.4 |
| ADD blind | -39.4, 38% | -26.6, 41% |
| ADD R1 | -38.6, 34% | -27.6, 36% |
| ADD R4 | -37.3, 22% | -28.8, 23% |
| With the 10% stop: HOLD / blind / R1 / R2 | -35.0 / -37.2 / -33.8 / -33.7 | -30.3 / -30.8 / -30.1 / -30.6 |

- R1 minus blind without a stop: +1.2 points in 2018-2026 (-0.3 to 2.8) and -1.8 in 2009-2017 (-3.6 to 0.2). Per
  year R1 beat blind in 8 years and lost in 9.
- CUT beat HOLD in 2018-2026 and lost to it in 2009-2017. Neither is a rule.
- In 2018-2026 the median liquid stock that fell 30% was another 15% lower 120 sessions later. That matches the
  momentum horizon in the literature (losers keep losing for 3 to 12 months).

## Breadth on the event day (30% fall, 120 sessions, all years)
| Share of stocks above their 50-session average | Events | ADD blind mean | Against the same-day market |
|---|---|---|---|
| Under 0.20 | 313 | +8.1% | +2.0 |
| 0.20 to 0.40 | 880 | -4.3% | -5.3 |
| 0.40 or more | 589 | -7.6% | -8.9 |

The order is the same at 20% and 40% falls and at 60 and 250 sessions. A 30% fall while the rest of the market is
healthy is the worst case to add to: the stock has its own problem. **The washed-out bucket is not a rule either:** its
313 events sit in 26 months, and by year the mean was +30% (2010, 2011), +11% (2020, 66 events), +66% (2025, 24
events) and **-9% in 2026 (136 events, the largest group)**.

## Checks
- **Lookahead.** Every add's fill is asserted to come after its trigger. For 300 sampled triggers per fall size the
  20-session averages and the breadth reading were rebuilt from bars cut off at the trigger date. All passed.
- **Bar sanity.** One-price bars are 31-39% of all bars in 2009-2013 but 0.1-1.4% of the liquid stock-days the study
  acts on. Filler rows (no volume, high = low) are dropped by the loader: 263,251 of 2,246,036.
- **Breadth gaps.** 611 of 4,334 sessions have no 50-session breadth reading, mostly 2009-2018. A missing reading
  counts as false, and 138 events are left out of the breadth table above.

## Survivorship check (added 2026-12-04, same day)
The exchange's own daily summaries (2021-11-23 to 2026-12-03, kept by the Brief) list every stock that traded each day,
so they hold the 98 stocks that later stopped trading for 30 days or more. The same 30% event, run on that panel with
every stock and with only today's Yahoo list (`scripts/research/idx_avgdown_survivorship.py`, output
`data/results/avgdown_survivorship.txt`). A stock that stopped inside the horizon is valued at its last close and at zero.

| 120 sessions | Events (stopped) | ADD blind mean / median | Hold | Hold + add |
|---|---|---|---|---|
| Today's list only | 1,051 (0) | -6.9% / -17.8% | -37.5% | -41.1% |
| Every stock, stopped valued at last close | 1,123 (8) | -8.7% / -19.0% | -38.7% | -43.2% |
| Every stock, stopped valued at zero | 1,123 (8) | -9.1% / -19.3% | -39.0% | -43.7% |

At 60 sessions the blind add goes from -3.9% to -5.0% / -5.2%. **The bias is real and makes every add look about 2
points better than it was; it does not change the verdict.** The eight stocks that stopped inside the horizon: COAL,
HILL, INCF, KAYU, LCKM, META, WIKA, WSKT. Only 2021-2026 can be checked: the exchange's files on disk start in Nov 2021.

## Limits
- **Survivorship.** The 2009-2026 panel is today's list. On 2021-2026 the gap was about 2 points on the add (above).
- **Not tested:** a cancel on a close under a chart level (the plans' own form; the stop here is a fixed 10%), more than
  one add, intraday fills, flow proofs (Bandar Volume), October 2026 onward (no event after mid-2026 has 120 sessions
  of future). The plans' own first six weeks are in [[2026-12-04 Scorecard of the average-down plans]].
- R2 to R4 are read on the R1 trigger day only. Prices are adjusted for dividends.

## Reading (literature, 2026-12-04, abstracts or summaries unless marked read)
- Disposition effect: Odean 1998, https://faculty.haas.berkeley.edu/odean/papers/disposition/disposition.html ;
  Barber and Odean 1999 (read), https://faculty.haas.berkeley.edu/odean/Papers/Courage/Courage.pdf
- Break-even effect: Thaler and Johnson 1990, https://ideas.repec.org/a/inm/ormnsc/v36y1990i6p643-660.html
- Momentum and reversal: Jegadeesh and Titman, https://www.nber.org/system/files/working_papers/w7159/w7159.pdf ;
  Lehmann 1990, https://www.nber.org/papers/w2533 ; Savor 2012,
  https://ideas.repec.org/a/eee/jfinec/v106y2012i3p635-659.html ; Campbell, Grossman and Wang 1993 (read),
  https://dash.harvard.edu/bitstream/1/3128710/2/campbell_trading.pdf
- Stops: Kaminski and Lo 2014, https://econpapers.repec.org/RePEc:eee:finmar:v:18:y:2014:i:c:p:234-254
- Kelly and ruin: Thorp (read), https://www.Gwern.net/doc/statistics/decision/2006-thorp.pdf
- Drawdown floors: Grossman and Zhou 1993, https://ideas.repec.org/a/bla/mathfi/v3y1993i3p241-276.html
- Cost averaging: Vanguard 2023 (read),
  https://corporate.vanguard.com/content/dam/corp/research/pdf/cost_averaging_invest_now_or_temporarily_hold_your_cash.pdf
- Adds by professionals: https://alphaarchitect.com/2014/11/does-doubling-down-work/ (Rhinesmith, summary) ;
  Marks, "Selling Out" (read), https://www.oaktreecapital.com/docs/default-source/memos/selling-out.pdf
- IDX price limits (broker reprints, no idx.co.id page read): lower limit 7% from 19 or 20 Oct 2026 to 31 Dec 2026,
  https://bcasekuritas.co.id/latest-news/news/bei-sesuaikan-kembali-batas-bawah-auto-rejection-efek-bersifat-ekuitas ;
  a symmetric limit from 1 Jan 2027 is reported (unverified),
  https://emitennews.com/news/bei-ungkap-alasan-pencabutan-arb-asimetris-15-mulai-1-januari-2027

Related: [[Averaging Down]] · [[Scale-In and Stop on Close]] · [[Market Breadth]] · [[Cross-Sectional Momentum]] ·
[[Short-Term Reversal]] · [[Kelly Criterion]]
