# Review of us_fundamentals: Filing Drift (2026-12-24)

**Verdict: HOLDS. The return is real in the data; the ride is rougher than claimed, and the real trading cost decides everything.**
Expect about 20% a year before you know the real fills, with a fall of up to 40%, not 28%.

| 2016 to 21 Dec 2026, after costs | A year | Sharpe | Worst fall |
|---|---|---|---|
| Lab's claim | 22.8% | 1.54 | 28% |
| My blind rebuild (own facts, models, simulator) | 19.9% | 1.47 | 19% |
| **Lab's scores, repaired, with the autumn 2026 season** (`returns_filing_drift_corrected.csv`) | **21.4%** | **1.36** | **40%** |
| The same at 2x costs | 13.6% | 0.86 | 46% |
| SPY | 14.2% | 0.83 | 34% |

| Year % | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Lab | 35 | 21 | -10 | 21 | 43 | -2 | 17 | 31 | 23 | 48 | 35 |
| Blind rebuild | 34 | 17 | -4 | 18 | 21 | -1 | 11 | 26 | 48 | 27 | 31 |
| Repaired | 38 | 22 | -10 | 3 | 60 | -5 | 17 | 31 | 24 | 49 | 24 |

## How I checked
I read the lab's report and notes first, so I knew the design (size band, windows, 12 models). I chose my own 71 account facts, wrote my own trees, ridge, spread estimate and simulator, and set them once, before opening the lab's code.
All 54 of my versions made money. Daily correlation with the lab's chain: 0.74. The lab's saved scores in my simulator give 22.3% a year and 0.996 correlation with its file, so its arithmetic is right.

## Faults
1. **Fills at a price the data does not have (repaired).** 66 of 1,042 picks were bought on a day with no price in the files, nearly all dead names priced from SEC fails-to-deliver prints. The lab used the last older price. I wait up to three sessions for a real print.
   The return hardly moves (21.9% before the autumn season), but the yearly choice then picks other versions in 8 of 11 years: Sharpe 1.40, worst fall 40% (August 2018 to March 2020). Leaving those picks out, or using Yahoo names only, gives Sharpe 1.41 to 1.42 and falls of 33 to 41%.
   With the versions the lab's fills chose, the fall is 30%. So the 28% was partly luck in the choice.
2. **2026 stops on 30 September.** With the lab's own live scores for October to December, 2026 makes 24%, not 35%.
3. **The SPY switch is not a second edge.** Rebuilt from my facts, the switch alone makes 7.4% a year, Sharpe 0.89 (lab 9.8%, 1.10; SPY 14.2%, 0.83). On the repaired book it gives 24.7% with my switch and 26.0% with the lab's, Sharpe 1.41 and 1.47, fall 39%: more market, not more skill. The lab says 28.5%, 1.61, 27%.

## What I tried to break and could not
- **Future data:** facts carry the later of their known dates, training windows close before each January, ranks use past filings only. All 912 of my picks are in EDGAR's own index, filed on or after the acceptance day I used.
- **Prices:** the biggest winners (Icosavax, GlycoMimetics, Ardelyx, FreightCar) match raw SEC prints. About 2.5% of Yahoo events have a wrong price level (missing split records); leaving them out moves my average pick from 5.6% to 5.4% over IWM.
- **Dead names:** SEC-priced and Yahoo-priced picks earn the same (5.6% over IWM each). Selling at the next real print instead of the last one does not lower the result.
- **Market exposure:** extra return over SPY and IWM 15.4% a year (t 4.1); money is invested about a third of the time.
- **Luck:** 100 random pickers from the same band average 1.3% a year, best 12.2%. All 54 versions side by side, with no choosing, make 16.7%, Sharpe 1.31.
- **The untouched season:** my own model, fitted on windows closed before 2026, ranks the October to December filings correctly (worst fifth -10.6% against IWM, best fifth +1.4%, rank correlation 0.19). Its 10 closed picks over 0.97 beat IWM by 7.0% on average. The lab's 18 made -0.8%. Too few to prove anything.
- **Costs assumed:** a second spread estimate (Corwin-Schultz) on the picks gives 0.69% a side against the 0.72% charged. Charging the larger of the two for each stock: 18.3% for the simple form.

## What can still break it
- **Real spreads and fills: NOT CHECKED.** At 2x costs it is no better than SPY; at 3x 9.4%. Stocks trading $1m+ a day only: 12.4%.
- **A few winners:** without the best 5, 10, 25 picks the chain makes 19.8%, 17.8%, 14.9%. The median trade makes 2.0%.
- **Timing:** one session late 16.3%.
- **Hindsight in the design:** the lab saw full-history results before it chose the band and the window. My rebuild uses the same design, so it does not remove this. Resampling months gives a 90% range of 12% to 33% a year.
- **NOT CHECKED:** the lab's 486-version chain (18.4%) and its live job end to end. Four live values I looked up at data.sec.gov were right.

## What to do
Paper trade the simple form (cut 0.98, 21 sessions, 20 names): 19.2% a year (about 18.7% with the autumn season), Sharpe 1.50, worst fall 21% after the repair, 822 trades, 56% winners. It is steadier than the five-version chain. Write down the bid and ask at every buy and sell: the book needs a cost near 0.8% a side.
Keep idle money in T-bills. Skip a pick when there is no price.

## Run
`ev.py`, `px.py`, `mod.py` (needs `mygbm.c`), `run1.py`; `attack.py`, `attack2.py`; `cmp.py`, `stress.py`, `last.py`; `ev_live.py`, `px_live.py`, `fresh.py`, `stress2.py`, `tail.py`. `book.py` has a self-check.
