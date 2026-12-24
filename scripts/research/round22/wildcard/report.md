# Lab wildcard, round 22: weekend moves of stock perps, and eleven ideas that died (24 December 2026)

**Verdict: no new book. One paper book gets better. Weekend Snapback (round 20) sells at the wrong hours: out Monday 01:00 to 04:00 UTC, when the shares are back, lifts its Sharpe from 1.79 to 2.39.
A second form that waits until Sunday evening earns less but falls far less (2.0% against 7.5%). Both MOONSHOT: 39 and 40 breaks of the market, all in 2026.**
I found the effect on my own, then `same.py` showed that round 20 had it already. So everything below is judged against that book, in one simulator, at the 0.20% a side its reviewer measured.

## Why it works
Binance trades contracts on US shares all weekend while the shares are shut. The names that wander off come back between Sunday 23:00 and Monday 03:00 UTC, as the overnight share market opens (00:00 or 01:00 UTC).
- Same clock on Monday to Thursday nights: -16 to +10 bp, nothing.
- Three weekends before a Monday holiday: nothing came back on Sunday night. It came on Tuesday 01:00 UTC, with the shares.
- Moves that Bitcoin explains (MSTR, COIN) do not come back: +17 bp against +105 bp.

## The two forms (rolling: settings chosen from earlier weekends only)
| 0.20% a side, 1x, March to 22 December 2026 | Total | A year | Sharpe | Worst fall | Won | t |
|---|---|---|---|---|---|---|
| Paper book as it is (rebuilt) | 32.3% | 45.5% | 1.79 | 7.5% | 59% | 1.5 |
| **A. Paper book, exits chosen from the past** | 35.6% | 50.3% | 2.39 | 4.8% | 62% | 2.1 |
| **B. Weekend Snapback 2, late entry** | 22.1% | 30.7% | 3.42 | 2.0% | 65% | 3.0 |

"A year" stretches nine months to twelve. Trust the totals.

**A.** The round 20 rule unchanged, but each place is sold in thirds at three exit hours: the best three of eleven on earlier weekends. Since July that is Monday 02:00, 03:00 and 04:00. Fixed form: 01:00, 03:00, 04:00.
At equal swings +26 bp a weekend, paired t 1.7 (fixed form 2.1, chosen with hindsight). On MEXC the fixed change gives Sharpe 2.70 against 2.12 (t 1.9). Of 3,000 random sets of three exits, 3% do as well.

**B, simple form.** US names with over $1m a day. Reference: price at 21:00 UTC on the last trading day. On the day before the next trading day read each move at 19:00 UTC, less the median name's move.
Over 1%: trade against it at 20:00, at most 10% a name and 100% in all. Skip it if Bitcoin explains over 20% of it (60-day beta times Bitcoin's own move). Out at 03:00 UTC on the trading day.
Rolling form: the best five of 200 settings (size of move, hour in, hour out, filter) on earlier breaks. Simple form: 672 trades, 58% won, winner +245 bp, loser -124 bp, worst -8.9%.
Against the paper book at equal swings: +65 bp a weekend, **t 1.3, not proven**. Correlation 0.45, so half and half gives Sharpe 2.49.

By month, B: Mar 0.0, Apr 0.5, May 0.1, Jun 4.7, Jul 3.0, Aug 0.4, Sep 0.9, Oct 6.7, Nov 0.9, Dec 3.2. A: 0.0, 0.2, -1.4, 7.8, 4.4, 3.1, -2.1, 9.0, 8.0, 2.6.

## Checks
- **Other venues, simple rule frozen first (no filter, before costs):** MEXC +61 bp a weekend (40 weekends, t 5.0), Hyperliquid +70 bp (46, t 4.9). They share the same weekends: this proves the prices, not three samples.
  The only earlier weekends (Hyperliquid, November 2025 to January 2026) gave +23 bp on 7 weekends, t 1.4.
- **Luck:** flipping a coin for each weekend does as well as B in 0.1% of draws, as the paper book in 6.6%. Without the best three weekends B keeps +10.5%, the paper book +1.1%.
- **Costs:** 110 random signals at the prices real takers paid: 1 to 2 bp a side for $2,000 to $10,000, if one waits up to ten minutes. At 0.40% a side B makes 16.4% (Sharpe 1.56) and A 32.5% (1.69).
- **Look-ahead:** 15 breaks replayed with the future cut away, no position changed. No share split falls inside a window.

## What could break it
- **One year only.** 40 breaks, and most of the money came from June on. The yearly test of the brief cannot be done.
- **The form was designed on the same weekends** that the rolling test uses. The test chooses settings, not the idea.
- **Small.** On Sunday evening the median name trades $5,700 on our side in ten minutes, and 63 of 672 trades meet an hour with under $2,000. With names over $20m a day B falls to 22.1% (Sharpe 2.10).
- The Thanksgiving break lost 2.0% in the plain form. Real news at a weekend hurts: worst single trade -8.9%.

## Sameness and live source
Closest book: round 20 Weekend Snapback, B 0.46 a day and 0.62 a week, A 0.58 and 0.55 (against the lab's own file). Source: Binance public hourly bars and funding, free, already used by `weekend_snapback.py`.
**Next live test: the Christmas break.** Signal Sunday 27 December 19:00 UTC, in at 20:00, out Monday 28 December 03:00 UTC.

## A known loser turned into a use: three tries, none worked
| Try | Result |
|---|---|
| IWM short only from open to close (that session made -0.4 bp a day since 2010, and -2.3 in 2000-09) as the hedge of Filing Drift | First looked good (Sharpe 2.18 against 1.93) because my all-day hedge was badly sized. Against the real hedge: -0.8 and +1.1 points a year (t -0.3, 0.5), worst fall 25% and 17% against 9% and 7% |
| Covered-call funds shorted instead of the index | Sharpe 1.89 at 3% borrow against 1.93. RYLD really costs 18% to borrow |
| Stocks with many undelivered shares as a do-not-buy list in Filing Drift | -2.8 points a year (t -2.6). All 25 random lists did better |

## Facts other than price: real, too small
| Fact | Result |
|---|---|
| Fails to deliver, $50-300m | Worst tenth -65 bp in 10 sessions (t -4.5), but useless as a veto |
| Share of volume sold short, $2bn+ | Lowest tenth +8 bp in 5 sessions (t 4.8), under the cost |
| 13F: holders adding less holders cutting | +92 to +173 bp in 21 sessions (t 2.8 to 2.9), then gone. Four dates a year |
| All of these in one yearly refitted score | Best 5% earn +3 to +16 bp in 10 sessions |
| Short interest, 2018 on | Most shorted tenth of $2bn+ -5 bp a month (t -0.2) |
| Insiders who stop their yearly sale | -11 bp a month against those who go on (t -0.7) |
| npm downloads of 54 software companies | Rank correlation 0.041 at best (t 1.8), nothing since 2020 |
| Futures positions, Nasdaq against S&P and Russell | Sharpe -0.70 to +0.63, no pattern |

Forward splits: +0.9% in ten sessions (t 1.7), median zero.
**SK Hynix against Samsung at night** (gap opens while Seoul is shut, closes at its opening): +35 bp a night at first, but +10 bp (t 0.5) in the strict rolling test on Hyperliquid. Not claimed; worth another look with more nights.

## Rebuild
`weekend_final.py` (rule B, calendar, rolling), `t29_compare.py` (paper book and changes), `t33_exits.py` (rule A), `t30_checks.py`, `t31_audit.py`, `t32_liquid.py`; venues `dl3.py` and `t20_fresh.py`; fills `t21_cost.py`. Prices: round19/frontier/data/tradfi. Bitcoin: `t24_split.py`.
Every version is in `trials.csv`.
