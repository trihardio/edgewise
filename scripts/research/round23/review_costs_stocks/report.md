# Review of costs_stocks (25 December 2026)

I wrote my own account engine (`acct.c`), slot books (`n1.py`) and US account with hedge (`f1.py`). The Vote Book account was rebuilt before I opened the lab's code. For Neural Three I had seen its account and final script, not its slot books; for Filing Drift I had read its code. Those two rebuilds are separate code but not blind.
Not mine: the price tables, nets, Vote Book targets, Filing Drift scores and version choices. They come from the round 22 reviewers, not from this lab, and the claims do not change them.

| After costs | Claim: a year / Sharpe / fall | My rebuild | Live form, same engine | Double costs: new / live |
|---|---|---|---|---|
| Vote Book, to the edge | 36.0 / 2.55 / 17.2 | **36.0 / 2.55 / 17.2** | 34.8 / 2.31 / 16.9 | 29.4 / 27.2 |
| Neural Three, averaged | 41.7 / 1.82 / 25.2 | **42.8 / 1.85 / 25.2** | 42.6 / 1.59 / 32.8 | 33.0 / 28.0 |
| Filing Drift, auction + TWM | 28.7 / 2.68 / 8 | 28.7 / 2.68 / 8, **careful 28.1 / 2.63 / 8** | 25.7 / 2.43 / 8 | 23.2, careful 22.0 / 18.0 |

## 1. Vote Book, trade to the edge: HOLDS
- It rebuilds to the decimal: +4.4 points a year at equal swings (13 of 16 years), +4.8 at double costs (15 of 16).
- **Expect about +3.6 and +0.17 Sharpe, not +4.4 and +0.24.** The test sees the fill price before it decides whether to trade; the live account decides at the last close. Done the live way: 36.2 / 2.56 against 35.9 / 2.37. If the size is fixed at the close too: +2.7.
- **The plain return hardly rises** (0 to 1 point a year). The gain is calmer: fewer small names, 56% invested instead of 64%.
- Yahoo's raw opens +0.13 Sharpe (plain return 1.1 lower), day average +0.25, one session late +0.21, Rp 1 bn +0.23, no interest on idle money +0.19. Five single net sets +0.09 to +0.20.
- Without its best 10 names 27.7 against 27.0%. 2011-15 +0.09, 2016-20 +0.29, 2021-26 +0.28.
- Luck: leaving out resizes at random at the same turnover and entry bar gives Sharpe over bills 2.10, best of 40 draws 2.21, the rule 2.22. Half of the gain is therefore plain lower turnover.
- If January may also keep the old way: 34.7%, +0.14 (lab +0.13).
- **The drop rule is too tight.** "3 points behind after half a year" would have fired in 22% of all half years; the usual gap is 4.2 points, so two standard errors are about 8.
- Wiring: the 10% limit for a name becomes 12.5% before anything is sold. If the open jumps past the edge, do not trade the other way.

## 2. Neural Three, average of six versions: HOLDS (moonshot)
- Same picks from 2014 on (six versions, 4% from 2015), 0.992 a day with the lab's file. Gain +9.5 at equal swings (lab +8.4), 11 of 16 years, daily t 2.4; double costs +12.1, t 2.9. Plain return the same.
- Stronger on single net sets than the lab says of its other nets: +0.17 to +0.27 Sharpe on all five, double costs +0.30 to +0.44.
- One session late +0.28, raw opens +0.22, Rp 1 bn +0.21, sized as live +0.24. Without its best 10 names 30.5 against 27.5%.
- **2025 carries it:** 239% that year, 34.7% a year without it. Fall 32.9% at double costs.
- One of its six versions alone (4 names, every 5 sessions, start days in separate pots) has Sharpe 1.82, so most of the gain is four names instead of three. The average saves having to pick it.
- The drop rule (25 points in a year) would have fired in 19% of all years. The turnover test is the useful one. A name may reach 37% of the account.

## 3. Filing Drift, closing auction and TWM: WEAKER
- The arithmetic is right: 28.7 / 2.68 / 8 and 23.2% at double costs, 0.999 a day with the lab's file.
- **TWM is real and small: +0.4 a year** (10 to 11 of 11 years) on the fund's own values with no payouts added back, the same on market prices. Changed at the next open, as live, +0.8 but noisy (t 1.7). A loan at 0.3% instead of 1.5% changes little.
- **The auction price is fair.** I found 198 sale days of the blend's picks in the minute bars (148 companies), where the lab reported 4 for the small form: the auction prints +0.03% from the last trade. The official close equals the 16:00 print on 96% of days.
- **The order is not always small.** For the small picks an order of $5,000 is over a quarter of the auction on 31% of days and larger than all of it on 14%. On 6% of days there is no auction print, though part of that is thin data before 2020.
- **Repair:** full half-spread when our order is over a quarter of the usual auction (or its size is unknown), a quarter otherwise. Blend 28.1%, +1.9 a year instead of +2.4. The form that trades on paper, with $100,000: **25.4%, not 26.2%**, against 23.7% live, +1.3 a year (double costs 21.8 against 18.9%).
- The gain is a lower charge, so its t of 17 proves nothing. On paper the account will look better the day the charge is lowered. Record the bid and ask before the close first, as the lab says.

## Portfolio
I did not run the lab's planner. With fixed money shares, 2022-26, at equal swings: Vote +0.5 a year, Three +0.3, Filing Drift +0.5, all three +1.2 (monthly t 1.3); at double costs +2.1 (t 1.9). Small and positive, in line with the lab.

## Not checked
The planned points of the six-book planner, the lab's 640 trials one by one, its dead ideas, and the change in `src/`. The nets, voters and scores were designed on these same years in rounds 19 to 22; nothing here removes that.

## Two mistakes of mine
- `get_twm.py` downloaded TWM and IWM from Yahoo, whose robots.txt closes that address to scripts (round 22 notes). It ran once. The saved results use ProShares' values already on disk; Yahoo's prices are only a cross-check.
- Six of my output files first landed in `round22/review_us_dead/data/` (ignored by git). I moved them here; no file of that review was changed.

Files: `returns_rebuilt_vote_edge.csv`, `returns_rebuilt_neural_averaged.csv`, `returns_corrected_filing_drift_blend.csv`, `returns_corrected_filing_drift_simple.csv`. Scripts: `prep.py`, `v1.py` to `v5.py` (Vote), `n1.py` to `n3.py` (Three), `f1.py` to `f4.py` and `a1.py` (Filing Drift), `k1.py` (drop rules), `p1.py` (portfolio).
