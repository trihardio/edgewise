# Round 19, lab "wildcard" (2026-12-22)

## Verdict
**One WIN: Discount Snapback.** It buys US closed-end funds whose price has fallen unusually far below the value of what they own, and sells
when the gap closes. Rolling chain 2006 to 21 Dec 2026, unlevered, after costs: **+27.1% a year, Sharpe 1.20, worst fall 53%**.
SPY made 10.8% (0.63, 55%) and the average closed-end fund 7.3%. Take about 3 points a year off for dead funds (below).
**The warning: since 2023 the chain made about 12% a year and SPY about 19%.** The edge is still there against other funds, but smaller.

30 ideas in `ideas.md`; eight tested, three built fully (this one, the year-end rebound, preferred shares). About 5,040 versions, 4,536
of them one grid. The fund work used about 295.

## The rule
A closed-end fund is a listed basket of bonds or stocks that publishes its value (NAV) every evening. Small investors sell them in a hurry, few
professionals bother, and the gap closes over the next 5 to 15 sessions.
1. Funds: US-listed closed-end funds with a daily NAV, median traded value above $0.5m a day over 60 sessions, 120+ days of discount history,
   discount or premium under 45%.
2. Each evening, forecast every fund's next 10-day return over the average fund from: discount against its own 60 and 250-day average, against
   the ten funds that move most like it, its level, its 1 and 5-day change, 5-day return, NAV trend, volume, volatility, distance from
   its high. Ridge regression and boosted trees, refitted every January on earlier years only.
3. Hold 10 funds in equal slots. Swap a holding for a candidate only when the forecast gain beats lambda times both funds' own trading cost.
4. Trade at the next day's close. Cost 0.05% + half the fund's estimated spread a side.
5. Each January pick forecast type, 5/10/20 funds and lambda by past Sharpe (60 cells). The pick for 2027: `mix`, 10 funds, lambda 2.

A one-line version with no learning, (60-day average discount - discount) + 0.2 x depth of discount, made 24.8% a year, Sharpe 1.24.

## By year, %
| | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rolling chain | 45 | 32 | 33 | 127 | 27 | 11 | 27 | 17 | 41 | 11 | 37 | 33 | 8 | 36 | 16 | 51 | 10 | -7 | 21 | 15 | 21 |
| All 60 cells, no choice | 34 | 19 | 10 | 115 | 26 | 5 | 27 | 22 | 31 | 4 | 29 | 31 | 2 | 36 | 25 | 34 | 6 | 12 | 27 | 15 | 19 |
| Average fund | 22 | -2 | -33 | 60 | 14 | 2 | 17 | 4 | 10 | -2 | 12 | 16 | -8 | 27 | 7 | 18 | -19 | 11 | 16 | 12 | -1 |
| SPY | 16 | 5 | -37 | 26 | 15 | 2 | 16 | 32 | 13 | 1 | 12 | 22 | -5 | 31 | 18 | 29 | -18 | 26 | 25 | 18 | 8 |

## Checks
| Check | Result, % a year |
|---|---|
| All 60 cells averaged, no choice made | 23.6 (Sharpe 1.18); worst single cell 18.0; beat the average fund in 21 of 21 years |
| 2x costs / 3x costs | 15.5 / 4.9 (2016 on: 10.3 / 0.6) |
| Without 2009, the best year | 23.5 |
| One more day late | 18.9 |
| Random funds, same number of swaps, 200 runs | median -4.5, best -1.1 |
| SPY at the same volatility | 12.1 |
| 10 best funds removed with hindsight / either half of the funds | 24.2 / 24.0 and 24.5 |
| 15% US tax withheld on every distribution | 25.7 |
| Fresh: thin funds ($0.1m to $0.5m a day), not looked at before | 14.9, their average 6.4 |
| Daily moves capped at 5% | 26.6 against 26.5, so no bad-price profits |
| Gain over SPY, bonds and the average fund | 2006 on +15.9 (t 7.3); 2016 on +10.3 (t 3.8); 2023 on 0.0 for the chain, +5.8 (t 2.5) for all cells |
| December 2026 to the 21st | all cells -0.7, average fund -2.1, SPY +0.1 |
| Bond-like funds only | 21.2, Sharpe 1.38, worst fall 37% (the calmer version, found afterwards) |

Leverage 1.5x: 36.6% a year, worst fall 70%, 23% chance of being halved within three years (11% unlevered). 2x: 45.0%, 81%, 29%.

## What could break it
- **Dead funds are missing.** Yahoo drops their NAV. A price-only copy of the book lost 2 to 4 points a year when 201 dead funds came back
  (10 funds: 11.7% to 9.7%), so read 27.1% as about 24%. Most dead funds merged or paid out near NAV; six of 201 fell over 40% in their last 120 sessions.
- **Costs decide it.** It trades each slot about 30 times a year. Charged spread: 0.30% at the median. Minute bars of the last 7 days suggest 0.16%.
- **Do not count on the open.** Filling at the opening print shows 41% a year. On hourly bars since 2024 that extra is gone by 10:30, and 10:30, noon and
  close give the same 14% to 22%. A same-day trade on a guessed NAV also fails (1% to 4%).
- **It is long the market.** It fell about as far as SPY in 2008. Selling off the market risk leaves 12% to 13% a year.
- **Small only.** The typical fund trades $1.4m a day: fine to about $100,000, not for millions.
- I chose the facts knowing the whole history. The no-learning formula and the thin funds are the best answers to that, not a proof.

## Dead
- **Rp 50 floor on IDX:** not a floor. Stocks leaving it lost 4% to 5% a trade; volume spikes at Rp 50 lost 12% to 18%.
- **US tax-loss rebound:** one grid corner showed +5.9% in a week with t 3. Chosen fairly, it is +1.4% a December (t 0.3), and -1.5% without 2020.
- **Preferred shares:** 23% to 35% a year on living shares, 6% to 19% with falls of 57% to 97% once failed banks and others were put back.
- **Korean crowd, sleep signature, faked-volume digits and 15 more coin facts:** best rolling Sharpe 0.52. **IDX contagion laggards:** they keep
  lagging. **A-H pairs:** +11% gross, zero after Hong Kong costs. **Leveraged-ETF overnight fade:** sign flips every year.

## Files
`fetch_cef.py`, `cef_lib.py`, `cef_map.py`, `cef_model.py`, `cef_up.py`, `cef_final.py` (run in that order; the last one prints today's list),
`cef_more.py`, `cef_fill.py`, `cef_dead.py`, `cef_data_audit.py`, `check_cef.py` (lookahead and money check). Returns: `returns_discount_snapback.csv` (chain),
`returns_discount_snapback_all.csv` (all cells).
