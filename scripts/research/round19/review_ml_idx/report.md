# Review of lab ml_idx (2026-12-22)

I wrote my own price panel, 52 facts, labels, nets and simulator from the claim and the lab's report, and ran both 2027 shapes before opening the lab's code.
Its code then gave me the list of 72 book shapes and the yearly choice rule, which I rebuilt in my own code.

| Rolling 2011 to 21 Dec 2026, after costs | Lab | Lab's saved scores, my prices, simulator and yearly choice | All mine (five net sets averaged) | All mine, one net set at a time |
|---|---|---|---|---|
| Neural Rank Book | 33.7% / 1.62 / -29.7% | 33.1% / 1.58 / -29.8% | **33.0% / 1.50 / -24.3%** | 22.8% to 34.0%, mean 30.5%; worst fall -37.6% |
| ... at 2x costs | 25.4% | 23.9% | 19.7% / 0.98 / -35.5% | 12.0% to 22.9% |
| Neural Three | 56.7% / 1.63 / -46.8% | 55.8% / 1.61 / -41.6% | **48.6% / 1.57 / -39.1%** | 31.2% to 61.5%, mean 53.0%; worst fall -51.0% |
| ... at 2x costs | 40.9% | 37.5% | 30.0% / 1.07 / -57.1% | 17.7% to 44.5% |

A year / Sharpe / worst fall. A change of shape is traded order by order in my columns: everything is sold and the new book is bought.

Mine by year, 2011 to 2026:
- Neural Rank Book: 32 47 16 23 -11 14 51 10 46 -3 167 28 -7 9 171 53. Without its best year 26.8%, without 2021 and 2025 20.3%.
- Neural Three: 50 55 28 62 2 84 60 7 14 -17 86 7 57 41 376 78. Without its best year 37.4%, without 2021 and 2025 34.5%.

## Verdicts
**Neural Rank Book: HOLDS.** Different facts, different nets and a different simulator find the same edge. Expect 25% to 30% a year before the hindsight below, not 34%.
**Neural Three: HOLDS as a moonshot, not as 56.7%.** It is the same edge with three names. Across ten separate net sets I got 28% to 62%, about 47% on average.

## What I tried to break
- **Future data:** none found. Labels end before each January, and facts use only that close. My own facts have no sector labels and still work.
- **A fault in my first pass:** I had used the share price as a fact. Before 2020 it is split-adjusted, so a low price gives away a later split. The lab avoids this.
  I dropped it and retrained. The first pass, with the fault, gave 27.3% and 40.9%. The rise after removing it is chance, so read every figure here as plus or minus 5 points
  (plus or minus 15 for the three-name book).
- **Dead names:** from 2020 they are in. Banning the 150 names no longer on Yahoo lifts the ten-name book from 61% to 67% a year in 2020-26 (lab scores), and leaves the
  three-name book at about 141%. Counting a holding as a total loss after 60 idle sessions changes nothing. Before 2020 only survivors exist, in training too; that cannot be repaired.
- **Fills:** buying and selling at the day's average price from 2020 changes the ten-name book from 26.5% to 26.7% and the three-name book from 45.8% to 46.4% (fixed shapes, my scores).
  One day late: 28.1% and 46.6%. Upper-limit opens, lower-limit locks, lots and the 5% volume limit are in my simulator.
- **Bad bars:** no trade of either fixed book contains a daily jump over 45%. The biggest winners (DMMX, BJBR, TFAS, NICL) build up over weeks or months.
- **Market exposure:** beta to the IHSG is 0.45 a day and 0.54 a month (three names 0.47 and 0.59). No borrowing. The IHSG made 2.1% a year.
- **Luck:** slow random ranks with the same shape and costs. Any stock: 1.9% median, 9.1% at the 95th percentile. Strongest fifth: 13.4% and 22.0%. My scores in that shape: 26.5%.
  Three names: strongest fifth 12.6% and 20.9%, against 45.8%.
- **Starting day:** my five net sets on five starting days give 24.1% to 33.4% (ten names) and 38.8% to 68.7% (three names).
- **Yearly choice:** not the source. The middle one of my 144 books made 29.3% a year.

## What is still weak
- **Hindsight that no rebuild removes.** The step from trees to nets, the six labels and the 75/25 mix with plain strength were set after seeing all years. The lab says so. Its chain
  from before the nets made 19.7%.
- **A few winners.** Lab scores, fixed ten-name rule: median trade -0.6%, mean 10.2%, and 3.4% without the best 5% of trades. Without its ten best names it makes 27.2% instead of 38.4%.
- **Size.** Rp 1 bn: 25.9% (ten names) and 25.5% (three names; the lab says 35.6%). Rp 5 bn: 10.5% and 8.0%. The three-name book is for about Rp 100 m only.
- **December 2026, the only fresh month.** Ten names: the lab's chain +0.7%, the lab's shape on my scores -2.6%, my averaged chain -16.2%, my single sets -14.4% to +0.4%; IHSG -3.8%.
  My -16.2% came from a different shape that still held TRUK, up over five times, when it fell. Three names: lab -1.4%, my averaged chain -12.6%.
  Books without a stop give back big winners fast.

## Error in the write-up
- **The history rule is wrong.** The claim says 60 or more sessions. A stock without a 252-session return gets no score, so the book needs about a year of history.
  With 253 sessions my ten-name book moves from 25.4% to 26.8%. Paper rules must say one year.

## Files
`panel.py`, `feats.py`, `nets.py`, `sim.py` (own build), `run1.py` (first run, before reading the lab's code), `cross.py`, `trades.py`, `hist.py`, `rolling.py`, `luck.py`, `dec.py`, `last.py`.
Series: `returns_rebuilt_neural_rank_book.csv`, `returns_rebuilt_neural_three.csv`. Not checked: the paper ranking script `live.py`, the linear and tree models, and the lab's trial count.
