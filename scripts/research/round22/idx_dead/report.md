# IDX table without its dead (24 December 2026)

**The fault told by round 21 was a mistake in a check. The table holds every company that died since 2020. The real hole is before 2020, and it is now mostly filled.
The IDX books hardly change: they sell long before a company dies. No new strategy came out of this lab.**

## What was wrong, and what was not
- Round 21 looked for price series that end, in an array where closes are carried forward (`round20/idx_improve/data/np/C.npy`). No series can end there. The day-traded array beside it has 45 that do;
  the full table has 96. The exchange's daily files hold 43 share codes that left since 2020, and all 33 companies the press lists as delisted from 2024 to 10 November 2026. No day is missing inside any company's life.
- **Before 2020 the table had only companies Yahoo still shows today.** 130 of 672 codes listed in January 2020 had no older price. On a day in 2019 it had 162 tradable stocks instead of 197.
- I found 115 of the 130 in two public Kaggle copies of Yahoo made before those pages went away (three of the rest were first listed that month). Checked: 98.5% of 61,602 closes equal the exchange's, split factors aside; 114 of 115 join the exchange's reference price.
- Still missing: at most 46 companies in 2011 (10%), 17 in 2019 (3%). They left before 2020 and no free price source was found.

## What each book makes: yearly choice from the past only, 1x, after costs, 2011 to 21 December 2026 (nine books: 2022 on)
| Book | Told so far | Old table, rerun | Repaired table | Repaired, a stopped stock is a total loss | ... without its two best years | Repaired, 2x costs | Sharpe | Worst fall |
|---|---|---|---|---|---|---|---|---|
| IDX Vote Book | 38.6% | 36.6% | 36.6% | **36.1%** | 23.8% | 26.6% | 2.27 | 18% |
| Neural Rank | 32.9% | 33.8% | 32.5% | **32.5%** | 22.5% | 23.4% | 1.64 | 23% |
| Neural Three | 48.4% | 55.8% | 42.8% | **42.8%** | 26.1% | 26.8% | 1.47 | 33% |
| 52-week Leaders | 34.9% | 35.0% | 38.3% | **37.4%** | 20.0% | 25.5% | 1.87 | 28% |
| Leaders Five | 35.5% | 35.6% | 48.5% | **51.6%** | 22.7% | 33.9% | 1.62 | 38% |
| Rescue | 19.9% | 20.0% | 15.5% | **15.1%** | 6.5% | 10.3% | 0.94 | 34% |
| Trend State | 18.6% | 18.6% | 16.9% | **16.8%** | 10.0% | 11.8% | 1.12 | 32% |
| Nine Books | 42.2% | 42.6% | 40.5% | **40.5%** | 19.3% | not run | 2.75 | 14% |
| Nine Books, do-not-hold list | 46.2% | 48.1% | 46.7% | **46.7%** | 26.4% | not run | 3.12 | 12% |

- **Plan with the column without the two best years.** 2021 and 2025 made most of every book. By year: `books_by_year.csv`.
- Write-downs of 50 and 90% lie within 0.7 points of one of the two repaired columns for every book (`books.csv`). A written-down stock frees its place, so the harsher case can come out higher.
- **One chain moves by luck when the table changes** (Leaders Five +13, Neural Three -13). Over all versions the repair costs little:

| Average of all versions, a year | 2011-19 | 2020-26 | 2011-26 | Versions lowered, 2011-26 |
|---|---|---|---|---|
| Leaders (1,440) | 27.8 to 26.9 | 57.7 to 58.0 | -0.4 | 53% |
| Neural (144) | 22.8 to 22.2 | 42.7 to 41.0 | -1.0 | 58% |
| Trend State (144) | 9.2 to 6.9 | 21.0 to 21.1 | -1.4 | 72% |
| Rescue (144) | 14.0 to 12.1 | 22.6 to 22.9 | -0.9 | 69% |

- So the Leaders and neural books were flattered by less than a point a year, Trend State and Rescue by about two points before 2020, and nothing was flattered by dead names after it.
- The do-not-hold list still helps: +6.2 points a year on the repaired table, +5.5 on the old one. 2026 is most of it (13% against 30%).

## Why the dead do so little harm
- Equal money in every tradable stock made 8.3% a year in 2011-19 on the old table and 6.1% on the repaired one (the IHSG without dividends: 6.1%). **A random buyer was flattered by 2.2 points a year.**
- Stocks that later died or froze lost 37% a year while still tradable in 2020-26. But of 119 that stopped trading for good, 8 were still tradable on their last day. The rest had become small or cheap long before.
- Since 2011 a tradable stock stopped for 60 sessions or more 31 times, 7 of them near a one-year high. Leaders held ITMA and TRAM, the Vote Book ITMA, Trend State those two and SIMA, Rescue TRAM, SIMA and NINE,
  the neural books none. TRAM came back 84% lower within 20 sessions.
- **Bound for the companies still missing** (38 left in 2011-19, 10 later): at the measured rates 0 to 0.4 points a year in 2011-19 for a fall of 50 to 100%. If every one had been tradable to its last day, and
  at the 95% upper rate: 2 to 4 points for the Vote Book, 4 to 8 for Leaders, 3 to 5 for Neural Rank, 7 to 13 for Trend State and Rescue, 9 to 17 for Neural Three. After 2020: nothing.

## Dead idea
**A filter against dying companies.** With perfect knowledge of which 135 would die, seven of the nine books earned the same or less in 2021-26 (Leaders 91.5 to 80.8, Vote 58.7 to 56.7). Rescue gained 1.7, Events 0.1.

## What could break this
- The 115 names carry no dividends before 2020, so they are slightly too low. Daily limits and exact splits before 2020 come from Yahoo, as in the old table.
- The neural nets were refitted on both tables with my own five seed sets, so "old table" differs from the reviewer's figure. The Vote Book uses those nets too; with the lab's nets it repeats round 20's years exactly.
- Fills, order size and the two big years are the larger doubts about these books. This lab did not touch them. At 2x costs the seven single books lose 5 to 16 points a year.
- Sources read: the exchange's daily files on disk, two Kaggle sets, sahamok.net (delistings 2009-20) and Fortune IDN (2024-26).

**Tier: no survivor, and none was the aim.** Live feed: the exchange's daily summary, already read every day, lists every company until it is struck off.

Files: `data/panel_repaired.pkl` (same shape as `round19/idx52w/data/panel.pkl`), `dead.csv` (140 codes with dates), `stops.csv`, `reopened.csv`, `coverage_by_year.csv`, `versions.csv`, `pool.csv`, `returns_*_repaired.csv`.
Rebuild: `names.py`, `need.py`, `fetch.py`, `add2.py`, `check.py`, `mirror.sh`, `patch.py`, `repair.py`, `panels.sh`, `table.py`, `rescue_sig.py`, `nets.sh`, `leaders.sh`, `r_trend.py`, `r_neural.py`, `r_vote.py`, `nine.py`, `final.py`, `bound.py`.
