# Review of idx_fast_strength: IDX Vote Book Plus (2026-12-24)

**Verdict: WEAKER. The book earns, but almost all of its claimed gain over the Vote Book comes from the lucky start day of a five-session calendar. Do not swap the Vote Book for it on this evidence.**

| 2011 to December 2026, Rp 100m, after costs | A year | Sharpe | Over bills | Worst fall | Gain over the Vote Book in the same engine |
|---|---|---|---|---|---|
| Lab's claim (reproduced exactly in the lab's engine) | 42.7% | 2.55 | 2.25 | 17.7% | +2.1 points, Sharpe +0.22 |
| Lab's engine, five start days averaged | 40.0% | 2.46 | 2.16 | 17.2% | -0.6 points, +0.13 |
| Own rebuild from the rule text, first start day tried | 37.8% | 2.32 | 2.01 | 20.3% | -0.9 points, +0.05 |
| **Own rebuild, five start days averaged (the number to use)** | **37.2%** | **2.30** | **2.00** | **20.0%** | **-1.5 points, +0.03** |
| The Vote Book in my engine | 38.7% | 2.26 | 1.97 | 22.2% | |

Rebuild by year, 2011 to 2026: +30 +64 +18 +11 -1 +64 +26 +11 +20 +17 +208 -3 +13 +26 +219 +30. Vote Book: +32 +68 +16 +9 -4 +59 +29 +10 +20 +20 +184 +5 +15 +34 +248 +32.
Corrected daily returns: `returns_vote_book_plus_corrected.csv`.

## The fault
Half of the 2,592 fast voters buy only every fifth session, counted from 4 January 2010. Those are 74% to 96% of the voters chosen each January. The start day is arbitrary and was never varied.
I moved only that day in the lab's own code (`labphase.py`):

| Start day moved by | 0 (claimed) | 1 | 2 | 3 | 4 | Vote Book |
|---|---|---|---|---|---|---|
| Plus, a year | 42.7% | 39.3% | 38.6% | 40.2% | 40.0% | 40.6% |
| Plus, Sharpe over bills | 2.25 | 2.10 | 2.08 | 2.12 | 2.14 | 2.03 |
| Fast voters alone, a year | 37.3% | 29.5% | 29.7% | 31.8% | 29.9% | |

- The claimed start day is the best of five. On the other four, Plus earns less than the Vote Book.
- Block draws of the Sharpe gain (5% to 95%): claimed start +0.22 (+0.08 to +0.37); averaged +0.12 (0.00 to +0.24). In my engine +0.03 (-0.08 to +0.13).
- The fast voters add nothing clear beyond the buy clock. Averaged Plus minus clocks only: +0.04 (-0.07 to +0.14) in the lab's engine, -0.02 (-0.12 to +0.07) in mine.
- The clock alone is worth +0.09 in the lab's engine (41.0%, fall 17.4%) and +0.05 in mine (38.3%, fall 21.0%). It was picked after 25 variants on the full history, so that is an upper bound.
- The repair is to run the weekly voters on all five start days and average them. Nothing is chosen that way.

## What held
- **Reproduction:** the lab's daily returns come back from its own code. The lab's targets in my account give 39.7%, Sharpe 2.42, against 38.5%, 2.23 for its Vote Book.
- **Future data:** none found. In my rebuild, prices after 5 June 2023 replaced by other days moved no target before that date.
- **2x costs, voters chosen at normal costs:** 28.5% against 27.7% for the Vote Book, fall 23.2% against 24.7%. It trades less, so it gains here.
- **Other tests, Plus against Vote Book:** one session late 34.5% against 36.4%; 0.5% extra a side 31.3% against 31.4%; Rp 1bn 37.9% against 39.5%; only names over Rp 3bn a day 24.7% against 22.7%.
- **Without the best year** 29.8% against 30.5%; without the best two 22.0% against 23.5%.
- Costs, lots, limit locks and the 5% volume limit are charged in both engines.

## Remaining gap to the lab
- About two points come from the panel and the account: the same Vote Book gives 40.6% there and 38.7% here, as found in round 20.
- My fast voters use a different session count from the lab's, so no start day of mine equals the lab's over all years. The lab's own stock list and breadth inside my voters change the gain by under 1 point.
- The rule text leaves out how the fifth session is counted.

## Sameness
0.97 daily and weekly with the round 20 reviewer's Vote Book. It would replace that book, never sit beside it.

## Not checked
Trade win rate and the 1,397 entry days; the yearly choice of share and clock (40.9%); the random-name and yearly-strength controls; real opening fills in names of Rp 1bn to 3bn a day; dead names before 2020 (survivors only).
The Vote Book half, its neural scores, panel and account engine are the round 20 reviewer's, not rebuilt again. I read the lab's report before writing my code, not its scripts.

Files: `fast.c`, `base.py`, `run1.py` (blind), `gap1.py`, `gap2.py`, `avg.py`, `cut.py`, `labphase.py`, `boot.py`; printouts in `data/`.
