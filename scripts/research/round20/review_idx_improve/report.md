# Review of idx_improve: IDX Vote Book (2026-12-23)

**Verdict: WEAKER.** The book is real after costs, but the claim is too high and rests on a data fault.

| 2011 to December 2026, Rp 100m, after costs | A year | Sharpe | Worst fall | Without best year | Without best two |
|---|---|---|---|---|---|
| Lab's claim | 43.2% | 2.39 | 17.9% | 32.9% | 25.2% |
| Lab's own engine, fault repaired | 40.6% | 2.31 | 17.8% | 31.4% | 23.5% |
| Rebuild from the rule text alone, own price panel | 39.8% | 2.31 | 22.3% | 31.3% | 24.9% |
| **Rebuild, voters scored the lab's way (the number to use)** | **38.7%** | **2.26** | **22.2%** | **30.5%** | **23.5%** |
| Rebuild at 2x costs, voters chosen at 2x | 28.4% | 1.74 | 23.6% | 21.3% | 15.7% |

Rebuild by year, 2011 to 2026: +32 +68 +16 +9 -4 +59 +29 +10 +20 +20 +184 +5 +15 +34 +248 +32. December 2026 to the 22nd: -3.7%.
Corrected daily returns: `returns_rebuilt_idx_vote_book.csv`.

## The fault
`build.py` saves the quoted price as `R.npy` and later the daily return as `r.npy`. This Mac's disk treats the two names as one file, so the price was
overwritten: BBRI reads 0.0033 where it should read 3010 (`Rcheck.py`). The engine divides by that number to round to lots. Two effects:
- No buy is made when the stock did not rise the day before and the buying day itself closes unchanged. That uses the close of a day whose open is being
  traded: future data. It hits 9.9% of tradable stock-days.
- Lots of 100 shares were not applied. At Rp 100m this matters little.

It touched the 904 voter accounts, the yearly choice and the traded account, and so every number in the lab's report that came from `sim.c`.
Repaired in the lab's engine: 43.2% becomes 40.6% (`labfix/`). Fix before wiring: give the two files different names.

## Remaining gap
- The rule text leaves out that voters are scored on accounts without breadth sizing, and Leaders from June 2006. Cost of following the lab: about 1 point.
- The fall of 17.9% is the lucky end. My panel gives 22.2% (20 January to 2 February 2026). The lab's repaired arrays in my simulator give 40.2% and 22.3%.
  In 30 runs where one stock-week in ten could not be bought: 36.8% to 40.3% a year, falls 20.6% to 23.2%. Block draws: middle fall 22%, 1 in 20 over 32%.
- Daily correlation of my rebuild with the lab's claim: 0.92.

## Tried to break it
- **Engine:** plain-Python versions of the account and three voters match `core.c`; one voter differs only by rounding at a percentile of exactly 0.90.
- **Nets:** five net sets trained by round 19's reviewer on his own facts give 35.4% to 37.6%. No future data found there in round 19.
- **Opens:** 2020-24 opens come from Yahoo. Where both sources exist (2025 on) 99.7% agree. In 2010-12 Yahoo's open equals the close on 96% to 99% of
  days, so those years fill at the next close: later than claimed, not earlier.
- **Fills:** all trades at the day's average price 35.3%; 0.5% extra a side 31.4%; one session late 36.4%; no interest 36.8%; Rp 1bn 39.5%.
- **Luck:** random names from the rules' own lists 27.2% (best of 12: 30.2%); any tradable stock 6.4%. IHSG 2.1% a year, beta 0.4.
- **Choice of voters adds nothing:** all 904 versions voting give 41.9%. The edge is the two families, which round 19 designed after seeing these years.
- **Joining:** 1.74 points of return per point of fall, against 1.26 (Leaders voters) and 1.62 (neural voters). In 3,000 draws the join beats
  Leaders on this in 95%, but the neural half in only 68%. The claimed 2.4 against 1.4 is too generous.
- **Few names:** without its best 10 names 27.7%, best 20 20.1%. Only names over Rp 3bn a day: 22.7%, fall 24.6%. Over Rp 10bn: 15.0%.
- **Dead names:** before 2020 only survivors are in the prices (2011-19: 24.9% a year). From 2020 every listed stock is in (58.8%, two huge years).

## Sameness
0.82 daily and 0.86 weekly with 52-week Leaders, 0.71 with Neural Rank. Run it in place of those two, not beside them.

## Not checked
Real opening fills on names trading Rp 1bn to 3bn a day; delisted names before 2020; the lab's side tests under "dead", which used the faulty file.

Order to rerun: `panel.py`, `scores.py`, `run1.py` (blind), `run2.py`, `gap1.py`, `tests.py nets|fills|noise|names|luck`, `extra.py`, `pycheck.py`, `Rcheck.py`.
The first reviewer wrote `panel.py` to `tests.py` and `labfix/`; I checked and reran them, and added `pycheck.py`, `Rcheck.py` and `extra.py`.
