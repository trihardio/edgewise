# The rule book of the index (round 22, lab ndx_rules, 24 December 2026)

**Verdict: two small MOONSHOTS, no WIN.** The Nasdaq-100's rules do say beforehand who comes in, who goes out and on which evening. The gain sits in one night, the night of the notice, and it is
small: 2.55% a year over Treasury bills for about eight nights a year. The monthly rule behind most of it ended in May 2026. From now on there are four known evenings a year.

## What was built
- `data/events.parquet`: 355 joiner and leaver lines from 2010 to 2026, with the notice day for most dates. Yahoo's link codes of three releases (000000 in July, 010000 in November, universal time) point to 20:00 New York time;
  Finviz lists the December 2026 release at 8:00 PM. So a notice is readable after the close, and the next open is the first fill.
- `wl.py`: the waiting line, Nasdaq companies outside the index by value. The company named during the year was first in line in 44% of 43 cases since 2015 and among the first three in 84%.
- `wts.py`: index weight of each member at month-ends. Companies dropped for low weight since 2022 (two spin-offs aside) stood under 0.10% at two month-ends in a row, as the old rule said.
- `q26.py`: the new quarterly rule (out when ranked past 125). From our data it gives the five joiners of 11 June 2026 as the first five in line and four of the five leavers, and no change in September. That is what happened.

## Survivor 1: Notice Night (MOONSHOT, an extra and not a book)
**Rule to April 2026.** At each month-end rank the waiting line. The notice is due after the close of the sixth session before the Monday that follows the third Friday. Buy the first in line at that close, short the same amount
of Nasdaq futures, close both at the next open. In December buy everyone the rank rule forecasts. Variants: every month, or only when a member stood under 0.10% twice (or under 0.09% the second time); first 1, 2 or 3; December in or out.
Each January the variant with the best t so far trades the year.
**Rule from May 2026.** Only the notices of March, June, September and December. Buy as many of the first in line as there are members ranked past 125 at the end of the month before.

| Rolling 2015 to 21 December 2026, after costs | |
|---|---|
| Nights, average, hit rate | 95, +0.33% (t 2.0), 53% up; average loss 0.59%, worst night -2.8% |
| A year over bills | 2.55% (4.60% with bills); Sharpe over bills 0.58; worst fall 5.5% with bills, 7.0% without |
| By year, % | 2015 -2.0, 16 -1.8, 17 -0.5, 18 +0.1, 19 +3.2, 20 +10.0, 21 -0.7, 22 +1.5, 23 +1.9, 24 +7.8, 25 +7.4, 26 +4.7 |
| Costs doubled, tripled | 1.58%, 0.62% a year |
| Without the best year; without the best three nights | 1.95% a year; +0.13% a night, t 1.2 |
| Same stocks on other nights | -0.15% a night after costs; 0.9% of 5,000 draws beat ours |
| QQQ and bills at the same swings | **5.47% a year against our 4.60%: this check fails** |
| Line without any hand fix, before costs | +0.39% a night, t 2.5 (with the fixes +0.36%, t 2.5) |

Before costs the first in line made +0.30% on second Fridays (180 months, t 2.7), and between -0.05% and +0.08% on the other Fridays. All other nights: -0.01% (3,415 nights). Second and third in line: about nothing.

**What weakens it**
- The first rolling run gave 1.25% a year (t 1.0). I then used the rule book's exact day instead of the second Friday and left out names already announced. Both are right by the rules, but I made them after seeing the result.
- 2012 to 2016 earned nothing. The low-weight rule ended in May 2026, and the new rule has given two dates so far.
- Fills: Yahoo's open is the first trade, not the auction. Exchange dates, listed share classes and broken share counts in the line were fixed by hand.

**December 2026, the last check.** The rule would have bought HLT, GM, EBAY, NTRA and ZS on 11 December. HLT (+0.5%) and GM (+1.5%) were named; EBAY (-0.7%), NTRA (+0.8%) and ZS (-1.9%) were not. Average +0.03%, or -0.09% after costs.
It missed Kimberly-Clark and Medline, whose values our table puts too low. The night is also the last one in the chain above; no variant was chosen with it.
Fast entry: SpaceX +1.6% v QQQ in its notice night (26 June 2026); Anthropic cannot be measured, the opening price is missing.

## Survivor 2: Thrown Out (MOONSHOT, thin)
**Rule.** A company that leaves the index between Decembers without being bought or moving to another exchange is bought at the first open outside, a fifth of the money each (less when more than five are open), the rest in QQQ.
Hold 20, 60, 125 or 250 sessions, with or without the December leavers: chosen each January by the best record so far.

| 2016 to 21 December 2026 | A year | Sharpe | Worst fall | Against QQQ |
|---|---|---|---|---|
| **Rolling** | **23.9%** | 0.89 | 44% | t 1.1; without 2026: 22.9 v 19.5% |
| Average of the four holds, no choice made, December left out | 28.5% | 1.10 | 39% | t 2.4; without 2026: 24.4 v 19.5% |
| QQQ; QQQ at the rolling form's swings | 18.7%; 20.5% | 0.78 | 35%; 39% | |

Rolling by year against QQQ, %: 2016 29/7, 17 27/33, 18 1/0, 19 21/39, 20 79/48, 21 33/27, 22 -35/-33, 23 81/55, 24 14/26, 25 22/21, 26 33/11.
- 35 names on 31 dates: +22.3% v QQQ after 125 sessions (t 2.6, 69% up). The five members with the nearest one-year return on the same days: +2.4%. Difference +19.9% (t 2.3); before 2026 +15.5% (t 2.6).
- **It does not travel.** S&P 500 leavers +1.9% (t 0.5), S&P 400 -2.4%, S&P 600 +11.6% with a median of -2.9%; December leavers of the Nasdaq-100 itself -3.9%. Atlassian (+211%) and the five of June 2026 carry 2026.
  The no-choice line was looked at after the rolling one.

## Dead
S&P joiners forecast before the notice (6 to 8% right). Quarterly weight cuts (11 dates; the names sold most did better, not worse). Russell forecasts: promotions to the Russell 1000 +1.9% v IWM in eight weeks (t 3.5), but only
+1.0% (t 1.3) more than names with the same past return. Strongest Few without first-year joiners: 40.0% falls to 32.1% a year. Strongest Few with the waiting line in its pool: no gain (t 0.5 at best).

## Sameness, sources, next date
- `same.py`: both "different". Notice Night's closest book 0.07 daily, 0.22 weekly. Thrown Out 0.69 daily with `filing_drift_spy`, just under the 0.7 line, and 0.81 with QQQ itself.
- Live: Nasdaq's symbol directory (exchange), SEC share counts times Yahoo prices (value), Invesco's daily QQQ holdings (weights, not tested for scripts), Nasdaq's releases (notices). Values must be checked by hand around mergers.
- Next notice: after the close of Friday 12 March 2027, from values of 26 February, in force on 22 March. On 21 December our table had two members at the edge: MSTR (125) and SNDK (126, but its share count looks broken).

413 looks in `trials.csv`; the S&P count of an earlier attempt is approximate. Code: `final.py` (after `ext wl wts picks ev1 ann`), `drop_final.py`, each through `./q.sh name script`.
