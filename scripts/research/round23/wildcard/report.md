# Lab wildcard, round 23 (25 December 2026)

**One result, a moonshot: Fix Clock.** Banks and importers must trade currencies at known minutes. Trading just before and after them made 2.1% a year over cash at 1x (2009 to 2026, rules chosen each January
from earlier years), Sharpe 1.26, worst fall 4.1%. Since 2017 it made 2.6% a year with Sharpe 1.74. **At double costs it makes nothing (0.0%).** The effect is well proven; the profit depends on trading for about 0.5 bp a side.

## The rule
All positions are in currencies, at most 1x the account, closed the same day. Three clocks that never overlap:
1. **Pay days in Tokyo** (5, 10, 15, 20, 25 and month end; the bank day before when banks are shut; about 71 a year). Japanese importers buy dollars at the 09:55 Tokyo fix. Long USDJPY from 08:00 to 09:30 until 09:52 to 09:57;
   short from 09:52 to 09:57 until 10:05 to 10:30. For 2026 the rule picked: buy 08:00 or 08:30, turn at 09:54 or 09:55, close at 10:15 or 10:20.
2. **Weekdays when Tokyo banks are shut** (about 15 a year). The importers are missing and the dollar falls: short USDJPY from 08:30 to 09:30 until 09:55 to 15:00.
3. **Last two business days of the month at the 16:00 London fix** (about 23 trades a year). When the S&P 500 rose this month (to the evening before), foreign holders have to sell dollars: short the dollar against EUR, GBP, AUD and JPY,
   a quarter each, from 10:00 to 15:00 until 15:59, then the other way until 16:30 to 18:00. The other way round when shares fell. Sizes: sign, the month's move over 4%, or only after moves over 2%.

Each January: on pay days the top tenth of versions of each leg by Sharpe over the last 8 years, on holidays the top 3 over 8 years, at month end the top third over all earlier years; only versions with a past profit after costs; averaged.
Costs: bars are read as bid prices, so a long pays the whole quoted spread when it opens and a short when it closes; plus 0.2 bp commission and 0.1 bp slippage a side. Spreads are Dukascopy's at that minute and year (2015 to 2026,
0.25 to 1.1 bp in the yen; the wide end is 08:00). Before 2015 nobody had quotes: 1.5 times the 2015-16 spread, 3 times before 2009. Interest is not needed: nothing is held over the New York close. The return is on top of what the cash earns.

## Rolling result by year, % at 1x after costs
| | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Costs 1x | 2.1 | 2.8 | -0.1 | -0.4 | 2.6 | 1.3 | -0.8 | 4.3 | 4.2 | 0.4 | 2.5 | 4.9 | -0.1 | 2.6 | 3.2 | 2.8 | 2.4 | 3.1 |
| Costs 1.5x | 1.3 | 2.0 | -1.3 | -1.6 | 1.4 | 0.0 | -1.6 | 3.1 | 3.2 | -0.7 | 1.6 | 3.9 | -1.0 | 1.4 | 2.1 | 1.7 | 1.4 | 2.2 |
| Costs 2x | 0.5 | 1.2 | -2.5 | -2.9 | 0.1 | -1.2 | -2.5 | 1.9 | 2.3 | -1.7 | 0.7 | 2.9 | -1.9 | 0.2 | 0.9 | 0.7 | 0.4 | 1.3 |

- 1,711 trade days, +2.2 bp a day after costs, t 5.4, 58% green; weeks 58%, months 63%. Worst day -2.65% (31 October 2011, Japan sold yen at 10:25). Worst since 2017 -0.70%. Without the best year (2020) 1.84%.
- By leg: pay days 1.19% (Sharpe 0.88), Tokyo shut 0.45% (0.75), month end 0.47% (0.54). Correlation between them about zero.
- Leverage is not an edge: 3x 6.4% a year and a 12% fall, 5x 10.7% and 20%, 8x 17.3% and 31%. No draw lost half within 3 years, but a day like October 2011 would cost 13% at 5x and 21% at 8x.

## Why I believe the effect
- **Found on one source, repeated on another.** Found in 2017-26 (LSE minutes). In 2001-16 (HistData, never opened here) the fall in the 20 minutes after 09:55 was -2.3 to -2.7 bp, t -5.9 in each half. It has the right sign in all 26 years from 2001 to 2026.
  Dukascopy, a third source, shows the same for 2015-26 (-2.3 bp, t -7).
- **Placebo:** on 384 weekdays with Tokyo shut nothing falls after 09:55 (-0.3 bp, t -0.9). It is in every yen pair and not in EURUSD.
- **Luck:** the same procedure on random other bank days: Sharpe -0.40 on average, best of 25 draws -0.08. Month end with shuffled share moves: best of 20 draws 0.30 against 0.54. A blind search over 65,520 cells puts the Tokyo pay-day fix at or near the top by itself.
- It has not faded: one fixed version nets 1.7 bp a pay day in 2009-16, 2.8 in 2017-21, 3.3 in 2022-26.

## What could break it
- **Cost.** Four sides on a pay day cost about 2 bp of a gross move of 4 to 5 bp. A standard retail account (1 pip spread, 0.6 bp) with a dealer mark-up loses. CME yen futures cost about 1.4 bp a round trip by my estimate from tick size and commission.
- **One minute late kills it:** turning at 09:55 makes 1.35% a year on pay days, at 09:56 0.42%, at 09:57 0.15%. Resting orders do not help: they fill on the losers.
- Pre-2015 costs are assumed. The holiday leg was seen in a placebo test over all years before it became a rule. The month-end leg is published research (Melvin and Prins, 2015); I looked at the whole sample before the rolling test.
- Two free data copies carry a wrong clock (see faults). Anyone rebuilding this must repair them first.

## What it adds
Against round 22's aggressive account (its tested days 2022-26, mean cut to the planned 17.6%, same bad-case fall by my own block draws, 23%): correlation 0.02. At 2x size +5.8 points a year with the tested edge, +1.5 with half of it, **-2.1 with the edge of double costs**.
So it is worth having only if real costs are close to the ones charged. `same.py`: different from all 392 files; highest daily correlation 0.10, weekly 0.42 on 117 shared days.

## Tier, paper test, live source
- **MOONSHOT.** It fails the double-cost line (0.01%).
- **First question on paper is the spread, not the profit.** End it on 31 March 2027 if the average measured round trip (spread plus commission) is over 1.5 bp in USDJPY, or whenever the account is 1.5% down at 1x.
  Keep it on 31 December 2027 if it is above zero after measured costs over about 95 trade days.
- Live: Yahoo `JPY=X`, `EURUSD=X`, `GBPUSD=X`, `AUDUSD=X` minute bars for the day (free), LSE Data's minutes the day after as the judge, Tokyo bank holidays from the law (`jpcal.py`), S&P from the app. Missing: a broker's real quotes at 09:54 and 15:59.
- Next dates (Tokyo): Wednesday 30 December (last bank day), 31 December and 1 January shut, 5, 8, 15, 20, 25 and 29 January. 08:30 to 10:20 Tokyo is 07:30 to 09:20 on this Mac. London month end: 30 and 31 December.

## Dropped (numbers in NOTES.md and trials.csv, about 69,000 cells)
Gold in the Shanghai morning (t 4.9, then broke on fresh holidays and in 2026), silver and oil into settlement (silver +6.9 bp became -8.6 after March 2025), stock indexes in the last half hour, the January reweighting of the commodity index,
standing bids under dollar coins (2.0% a year, 0.1% with UST), Tokyo's dividend dates, and every other hour of ten currency pairs.

## Code
`dl_hist.py`, `dl_lop.py`, `dl_lop2.py` (downloads), `fx0.py`, `fx5.py`, `spread.py` (tables), `fx6.py`, `yen1.py`, `yen3.py`, `me.py`, then `fixclock.py` (final numbers, writes `returns_fix_clock.csv`). `late.py`, `check.py`, `yen2.py`, `clk2.py`, `clk3.py` are the checks.
