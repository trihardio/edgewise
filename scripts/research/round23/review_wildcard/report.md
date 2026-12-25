# Review of lab wildcard, round 23: Fix Clock

**Verdict: HOLDS, as a moonshot that lives or dies on cost.** I rebuilt it from the words and the raw minute files before opening the lab's code. The numbers come back, and none of the attacks below broke it.

| 2009-2026, 1x, after costs | A year | Sharpe | Worst fall | At 1.5x costs | At 2x costs |
|---|---|---|---|---|---|
| Lab | 2.12% | 1.26 | 4.13% | 1.06% | 0.01% |
| My rebuild, rule as the lab's code runs it | 2.08% | 1.23 | 4.72% | 0.98% | -0.10% |
| My rebuild, rule as the lab describes it | 2.28% | 1.43 | 3.25% | 1.30% | 0.34% |

Daily correlation with the lab's file: 0.97 as coded, 0.84 as described.

## Correct before it goes on paper
**The description and the code are two different rules.** The claim says three day sets (all six pay days, 10-15-20-25, all but the 5th). The final code (`fixclock.py` uses `allv` of `yen1.py`) uses only "all six pay days":
30 long and 30 short versions, top 3 of each. The day sets exist only in the older `fx6.py`. Both forms work. The lab's published returns belong to the coded one. Choose one and write it down.

## What I tried to break
- **Clocks.** US 08:30 releases put the HistData copy on New York time + 5 h and the LSE minutes on true UTC. The lab's repair is right. Bars are labelled by their start, so the open of 09:55 is the price at 09:55:00.
- **Another price source.** Tokyo legs on the same 985 days since 2015: 2.13% a year on HistData/LSE prices, 2.06% on Dukascopy prices.
- **Bid bars.** LSE bars sit 0.3 to 0.8 bp under Dukascopy's, so reading them as bid prices is fair. The gap widens around 08:00, which flatters a long from there by about 0.3 bp; the full 08:00 spread that is charged covers it.
- **Holiday spreads.** The lab assumes 1.5 times a pay day's. Real ones since 2017 are about 0.4 to 0.6 bp, close to a pay day's, so the lab was strict there.
- **Lateness.** With the choice unchanged and every turn one minute late, the described form drops from 2.13% to 1.61%. In the coded form the long leg drops from 0.40 to 0.11% and the short leg from 0.77 to 0.43%.
  The price is flat from 09:54 to 09:55 and falls 0.9 bp in the minute after. Always planning the turn at 09:54 costs little (1.93% against 2.13%), so aim early.
- **Hindsight in the short leg.** Exits stop at 10:30, and the notes show later exits lost 4% on 31 October 2011. With exits up to noon allowed: 2.23% a year, Sharpe 1.13, worst fall 5.5%, and -4.1% on that day.
- **Hindsight in the holiday leg** (seen on all years first): without it 1.78%, Sharpe 1.21. Pay days alone: 1.35%, 1.13.
- **Luck.** The same procedure on random other bank days: Sharpe -0.59 on average, best of 20 draws -0.16, against 1.13.
- **Choice of rule.** All versions averaged 1.65%; one version 2.31%; look-back 5, 12 or all years 1.98 to 2.15%.
- **A few days.** Without the four yen intervention days I listed 2.19%. The ten best days make 21% of the profit.

The checks from "Lateness" down ran before I repaired three false holidays and one missed holiday in my own calendar (Yahoo's Nikkei file has gaps). That repair moved the described form from 2.13 to 2.28%. The lab's calendar was right.

## Weak points
- Extra cost per round trip, coded form (`save_coded.py`): +0.25 bp leaves 1.60% a year, +0.5 bp 1.23%, +1.0 bp 0.43%.
- Costs before 2015 are assumptions, not quotes. Since 2017, with real spreads: 2.71% a year and Sharpe 1.83 as coded; 0.54% at double costs.
- Month end alone is weak: 0.42% a year, Sharpe 0.47.
- Broker quotes were not tested. The spreads are Dukascopy's; a normal retail account is dearer.
- The stop at 1.5% down is close to the worst fall since 2017 (1.55% as coded), so a working edge could trip it about once in ten years.

## What it adds
Own block draws, same bad-case fall as round 22's aggressive account, Fix Clock at 2x money: correlation 0.00; +6.3 points a year with the rebuilt edge, +3.8 at 0.5 bp more cost, +2.4 with half the edge, -1.0 at double costs. The lab had +5.8, +1.5 and -2.1.
The lab shrinks Fix Clock together with the account; I shrink only the account. This is not the portfolio lab's simulator.

## Files
`prep.py` (tables), `rebuild.py` (the rule), `final.py` (both forms), `attack.py`, `attack2.py`, `attack3.py`, `gaps.py`, `adds.py`, `clock.py`, `bid.py`.
`returns_fix_clock_as_coded.csv` matches the lab's rule; `returns_fix_clock_rebuild.csv` is the described rule.
