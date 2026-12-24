# Lab nasdaq_small: small Nasdaq companies (round 22, 24 December 2026)

One book survives (**Overlooked Results**) and one list (**do not hold**, `do_not_hold_2026-12-21.csv`). About 2,800 versions were tried (`trials.csv`).
Prices: round 19's table with the dead companies in it, 2010 to 21 December 2026. SEC texts: 31 phrases searched through SEC full-text search, 2010 to 2026.

## 1. Overlooked Results. Tier: WIN
**Rule.** US company worth $40m to $300m, share price $2 or more, measured half-spread under 1.5%.
1. It files an earnings release (8-K item 2.02) that was public before the open, and that session closes 5 to 8% higher or more.
2. Rank the jump against those of the previous 250 sessions with a ridge regression fitted each January on earlier jumps only (`jr.py`: price path, volume, size, accounts). Keep the best 20 to 50%.
3. Also take the first 8-K in 63 sessions in which a company raises its own guidance (up to $1bn). This part adds nothing: without it 18.4%, hedged 14.3%.
4. Buy in the closing auction of the next session, 20 or 30 equal slots, hold 21 to 63 sessions, no stop. Idle money earns the bill rate.
5. Hedged version: short IWM for the invested share of the evening before.

216 combinations of those settings; each January the five with the best Sharpe since 2015 trade the next year. Costs: measured half-spread plus 0.05% a side.

| 1x, after costs, 4 January 2016 to 21 December 2026 (2,758 days) | a year | Sharpe | fall | 2016 to 2026 |
|---|---|---|---|---|
| **Next close (the claim)** | **17.9%** | 1.16 | 40% | 7 16 12 19 33 15 -4 50 32 11 14 |
| **Next close, hedged (the claim)** | **14.2%** | 1.43 | 15% | -0 12 16 10 20 9 16 31 28 7 10 |
| at 2x costs, plain / hedged | 12.0 / 8.6% | 0.82 / 0.90 | 45 / 17% | |
| without 2023, plain / hedged | 15.0 / 12.6% | | | |
| Bought at 15:50 on the day of the release | 19.6% | 1.32 | 28% | 5 15 7 19 38 15 -4 50 59 5 21 |
| the same, hedged | 16.3% | 1.52 | 12% | -2 11 11 12 24 11 19 33 50 1 17 |
| IWM | 9.6% | 0.52 | 41% | 22 15 -11 25 20 15 -20 17 11 13 10 |
| SPY | 14.2% | 0.83 | 34% | 12 22 -5 31 18 29 -18 26 25 18 8 |

**Yahoo's open gave 21.2% (hedged 19.5%). It is not claimed:** that price is the first trade of the day, not the auction.

**How often it is right (next close).** 1,457 purchases in 633 companies on 783 different days. 52% win. Average trade +5.1%, median +0.7%, average win +23.3%, average loss -14.9%, worst -68%.
The gain comes from a few big winners: without the best 30 purchases the sum of all trades falls from 73.8 to 38.4 (in units of one position).
Green: 53% of days, 58% of weeks, 65% of months (hedged 52, 54, 64). Worst day -10.5% (hedged -4.5%), worst month -21.6% (hedged -7.5%).

**Luck checks (30 runs each, same months, same number, same costs)**

| | plain, mean / best | hedged, mean / best |
|---|---|---|
| random earnings releases | 1.1 / 3.0% | -2.2 / -0.5% |
| the same jumps with shuffled ranks | 7.0 / 11.3% | 2.9 / 6.6% |
| ours | 17.9% | 14.2% |

IWM at the same swings: 7.8% a year. Over IWM, SPY and Filing Drift together: +7.0% a year (t 2.2). All 216 versions are positive (8.6 to 28.0%, median 19.5%).

**Stress, plain / hedged:** one session later 15.1 / 11.8; $5 and more 13.0 / 10.5; $250,000 traded a day 13.1 / 10.8; **$1m traded a day 8.9 / 6.4**; even-numbered companies 14.8 / 11.7, odd-numbered 9.7 / 7.4 (each half fills only
about 27% of the money). Other rankings give 17.0 to 19.9 / 13.4 to 14.5: the choice of ranking hardly matters, having one does. Unranked jumps beat IWM in each of the 15 years 2012 to 2026, but by only 0.1% in 2026.

**Sameness.** Closest: Filing Drift (`filing_drift_spy`) 0.66 a day, 0.68 a week for the plain book; hedged 0.15 and 0.20. Different, but the plain one is near the line.
**What it adds to Filing Drift: a smoother ride, not a higher return.** Two separate halves, hedged: 20.7% a year, Sharpe 2.43, fall 10% (Filing Drift alone 27.0%, 2.22, 8%). In one shared account at equal swings it costs 1.5 points a year (t -0.8),
and with only Filing Drift's idle money 2.6 points (t -1.5). So: its own small account, never a part of Filing Drift's.

**What could break it**
- It lives in thin stocks: the median pick trades about $1.1m a day. Fine for $3,000 orders, not for $100,000 ones.
- This lab found the effect (jumps drift only in companies under $300m) in the same 2010 to 2026 data. The yearly choice of settings is honest, the choice of the idea is not blind. Drift after earnings in small stocks is an old, published effect, which helps.
- Spreads are estimated from daily highs and lows, not quotes. 22% of the purchases were in companies that no longer trade.
- The 15:50 version assumes the price at 15:50 equals the close.

**Live source, free.** Earnings releases with their acceptance time: SEC full-text search or data.sec.gov company lists (Filing Drift reads the second already). Closing prices and volume: Yahoo. Shares: report covers on data.sec.gov.
**Simplest version to wire** (`live.py`, `returns_overlooked_results_simple_hedged.csv`): earnings jumps only, ranking on price and volume only, next close: 20.3% (Sharpe 1.26, fall 28%), hedged 14.1% (1.24, 11%), 2x costs 13.9 / 8.1%. It needs no accounts and no text search.
Settings for 2027 on data to 21 December: cap under $150m, best 20%, hold 21 sessions, and a rise of 5 or 8% with 20 or 30 slots. Last signals: HOFT (14 December), CULP and VRA (11 December).
`robots.txt` of the full-text search host answers 403, as any unknown path does there; the search itself answers our plain reader. The lead should decide whether the app may use it.

## 2. Do-not-hold list ($40m to $1bn)
First flag of its kind in 63 sessions, from the next open, 63 sessions minus IWM, nothing booked when trading ends:

| reason | cases | mean | lose to IWM | years below IWM |
|---|---|---|---|---|
| reverse split (a full year) | 1,512 | -39% | 81% | 14 of 14 |
| equity line signed | 1,129 | -19% | 76% | 14 of 15 |
| filing score, worst 5% | 2,217 | -17% | 73% | 11 of 12 |
| S-1 while already listed | 1,196 | -16% | 71% | 15 of 15 |
| PRE 14C or DEF 14C | 307 | -13% | 71% | 12 of 15 |
| bid price notice | 447 | -11% | 72% | 13 of 15 |
| says it regained compliance | 922 | -10% | 69% | 12 of 15 |
| late report | 2,494 | -9% | 66% | 15 of 15 |
| registered direct offering | 872 | -9% | 69% | 14 of 15 |
| form D / 3.02 / 3.01 | 1,861 / 4,853 / 1,892 | -7 / -7 / -6% | 65 / 65 / 57% | 12 / 13 / 13 of 15 |
| jump over 6% on news without figures, under $150m | 3,873 | -3% | 64% | 14 of 15 |

- Kinds chosen each January from earlier years only: 8,642 flags from 2014 on, below IWM in 12 of 13 years, 66% lose to it (`data/today.txt`).
- **Three or more reasons at once: 71% fell in the next half year, 76% lost to IWM, median -31%** (2,510 cases, 1,477 companies). Five or more: 79% fell, median -43% (`data/sure.txt`). This is the most accurate statement of the lab.
- On 21 December 2026: 239 of 1,284 companies flagged, 88 with two or more reasons.
- **It does not improve the books that run.** Filing Drift hardly buys such companies (gain 0.0 to 0.4 points, t 1.2). Insider Scorecard gains 1.1 points a year (t 1.2) with the narrow list and loses 0.9 with a wider one.
- **It is not a short.** Worst 5% shorted with the borrow fee: 4.6% a year, Sharpe 0.42, -8% at 2x costs. Reverse splits shorted: the $40m to $2bn book lost 98% at its worst.
Use: a warning beside a US stock in the app, and a filter for every small-company pick.

## 3. Dead
See `trials.csv`: contracts and big orders (-2.3% in 63 sessions), new buybacks (+1.8%, about the costs), first profit (Filing Drift already ranks it), savings banks (1.8% over banks and IWM, t 0.8), spin-offs (51 events), a book of every good filing
(15 to 20% a year with falls of 28 to 56%), phrases in the ranking (no change).

## 4. Faults
- Round 19's price table books a 50% loss when the last print is "unexplained". 746 of those were takeovers or orderly exits by their own filings; `lib22.ENDOK` repairs them. It punished longs and flattered shorts.
- `jr.npz` was overwritten by a second import of `jr.py` during this run; `jr.py` now merges.

## Files
`fills.py` (claim), `checks2.py` (luck, stress), `onepot2.py`, `onepot3.py` (with Filing Drift), `today.py`, `sure.py` (list). Run order from nothing: `ev1.py`, `k8_tab.py`, `hs.py`, `pull.py`, `raise_tab.py`, `ml1.py b k8_x.npz`, `jr.py`, `jr2.py`, `jr4.py`, `fills.py next jr1.0`, `checks2.py next jr1.0`.
