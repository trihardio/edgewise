# Round 22, portfolio lab (25 December 2026)

## Verdict
**This round makes the round 21 accounts a little safer, not much richer. Plan on 13%, 18% and 20% a year (steady, aggressive, moonshot), with a bad-case fall of 25%, 35% and 39%.**

- **Round 21's plan was about 1 point too high.** Its six books, measured again in this round's more careful simulators, plan 12.7, 17.1 and 19.5% a year, not 13.8, 18.5 and 21.0%. About half of the gap is the dead US companies missing from Filing Drift, half is stricter IDX fills and a stricter Lean.
- **Against that fair base the changes add 0.4 and 0.6 points of planned growth** (steady, aggressive), about the size of the noise. The moonshot gains nothing in growth: I cut its US borrowing, because round 21's 1.5x breaks the margin rules on 17% of days.
- **The change that helps most is Filing Drift on fresh news only**, then holding both lean accounts in one. Both are small: neither clears my 0.5-point line at 1x and at 2x. The new Vote Book and Neural Three change nothing here.
- **The best new idea is the Nasdaq Day Book, for later.** It cuts the bad-case fall from 35% to 31% at the same plan, but it needs an account of about $310,000.
- **Green every day is not on offer.** Expect 53 to 54% green days, 59 to 60% green weeks and 67% green months, and a red run of 8 or 9 days at some point in three years.

## 1. Which new books improve the round 21 accounts?
"Added" is planned growth a year at the same bad-case fall, with crypto at 1x / 2x. Under 0.5 is noise. Old and new form of a book always come from one simulator.

**Changes to books that already run**
| Change | Added | Tested gain at equal swings, 2x (5% to 95%) | Weekly correlation with the old form | Decision |
|---|---|---|---|---|
| **Filing Drift, fresh news only, hedged** | **+0.5 / +0.4** | +1.5 a year (+0.6 to +2.5) | 0.86 | **In** |
| **Both lean accounts in one** | **+0.2 / +0.5** | +2.2 (+0.3 to +4.3) | 0.84 | **In** |
| Lean All Exchanges | -0.6 / -0.5 | +1.4 (-0.7 to +3.6) | 0.86 | Same bet, calmer and poorer. Out |
| Vote Book sooner, 1% band | +0.1 / 0.0 | +0.5 (-0.2 to +1.1) | 0.97 | Same bet. In, it costs nothing |
| Vote Book sooner, band chosen each January | 0.0 / -0.2 | -0.1 (-1.1 to +1.0) | 0.95 | Out: take the 1% band |
| Neural Three on five weekdays | 0.0 / 0.0 | 0.0 (-0.4 to +0.3) | 0.84 to 0.90 | Same bet. In: it ends the lottery of the start day |
| Crash Net, all versions (as a seventh book) | -2.8 / -2.6 | +5.7 (t 4.1) | 0.66 | Better than the old one, but plans 6% a year. No place here |
| Venue Fade, all versions, one account (as a seventh book) | -3.7 / -5.2 | +0.2 (t 0.3) | 0.78 | The same: plans 6% |
| Weekend Snapback, new exits | not measured | | | Nine months of history. Out by rule |

**Later: no paper account or no price source yet**
| Book | Own plan | Added | Same bet as (weekly) | What is missing |
|---|---|---|---|---|
| **Nasdaq Day Book** | 10.8% | **+0.9 / +1.2** | none (0.22 Engine A) | Account. A live 5-minute feed. $50,000 inside the book for whole contracts |
| Opening Auction Pairs | 7.5% | +0.5 / +1.0 | none | Prices at 09:27. Its plan is only 3.5 points over cash, under my 4-point rule |
| Overnight Auction Pairs | 5.6% | -0.2 / +0.1 | none | Prices at 15:50 |
| Echo Book | 7.6% | -0.2 / 0.0 | none | Real auction prices of its names. Its returns stop in February 2026 |
| Year-High Leaders | 11.7% | -0.4 / -0.4 | 52-week Leaders 0.68 | Account |
| Strongest Few, for Engine A | 15.3% | -0.4 / -0.4 | Engine A 0.65 | Account |
| Report Day | 7.4% | -0.6 / -0.6 | Report Week 0.69 | Account; evening prices |
| Report Week, hedged | 6.8% | -0.6 / -0.8 | Report Day 0.69 | Account |
| Overlooked Results, hedged | 6.7% | -0.6 / -0.6 | none | A daily scan of small companies' results |
| Commodity Mix | 6.5% | -0.8 / -0.7 | round 19's Trend-carry 0.49 | Account |
| China Commodity Ranks | 4.3% | -1.2 / -1.0 | none | Account; a way into Chinese futures |
| Coin Pick Book | 12.3% | -1.1 / -1.4 | Flow Book 0.46 | Account |
| Thrown Out | 7.0% | -1.1 / -1.1 | Engine A 0.56 | Account |
| Gate Crowd Book | 7.5% | -1.8 / -2.4 | Flow Book 0.42 | Account |
| New Three, for the Vote Book | 6.6% | -1.8 / -2.1 | Vote Book 0.78: same bet | Account |
| Crowd Fade, for Lean | 9.6% | -0.7 / -1.6 | Lean 0.65, same family | A Bybit reader |

- **Out without a test:** TruEV (a few hundred dollars at most), After a Scare and Notice Night (they plan less than cash), Weekend Snapback 2 (nine months), Opening Range Break v4 (no yearly chain), Insider Scorecard in the evening (loses 7% a year at double costs even before its dead companies are counted).
- **The three Green Days accounts** are mixes of these books, so I only compare with them (section 3).
- **Why good books score below zero:** each dollar for them leaves a book with a higher plan, and coin books fall together on a day like 10 October 2025.
- **None of about 40 older paper books earned a place either.** Best were Leaders for the Vote Book (+0.5 / +0.7, the same bet, and nobody reviewed its repaired figures) and Kick-off Short (-0.7 / +1.1, fits only about $5,000).

## 2. The three accounts
The same six books in each. Every January they get equal risk from earlier data only. Money moves between the three places once a year.

| | Steady | Aggressive | Moonshot |
|---|---|---|---|
| Money: crypto / IDX rupiah / US broker | 35 / 26 / 39% | 36 / 26 / 39% | 36 / 26 / 39% |
| Flow Book v2 with the list (share of the whole account) | 19.6% | 39.8% | 44.8% |
| Both lean accounts in one | 15.4% | 31.4% | 35.4% |
| IDX Vote Book, one session sooner, 1% band | 15.9% | 15.8% | 15.8% |
| IDX Neural Three, five weekdays | 10.0% | 9.9% | 9.9% |
| US Leveraged Engine A | 8.1% | 8.1% | 10.1% |
| US Filing Drift, fresh news only, hedged | 30.9% | 30.6% | 38.3% |
| Crypto size / US size / total (the IWM short comes on top) | 1x / 1x / 1.0x | 2x / 1x / 1.36x | 2.25x / 1.25x / 1.54x |
| Smallest sensible account | $34,500 | $34,500 | $34,500 |
| **Planned a year, middle (5% to 95%)** | **13.1% (-1 to 29)** | **17.7% (-2 to 42)** | **19.6% (-3 to 47)** |
| **Planned worst fall in 3 years, middle / bad case (1 in 20)** | **10% / 25%** | **13% / 35%** | **15% / 39%** |
| Planned worst month, middle / bad case | -5% / -17% | -6% / -25% | -7% / -28% |
| **Chance of losing half in 3 years** / of being down | **under 0.1%** / 6% | **0.4%** / 8% | **0.9%** / 8% |
| Half of the planned edge: a year / chance of losing half | 6.6% / 0.1% | 7.9% / 1.1% | 8.4% / 2.2% |
| Planned at double costs | 7.1% | 9.7% | 10.5% |
| Tested 2022 to Nov 2026, a year in dollars (rupiah) | 44% (52%) | 61% (70%) | 70% (79%) |
| Tested Sharpe / worst fall / worst month | 4.1 / 7.8% / -2.0% | 4.1 / 9.6% / -3.4% | 4.1 / 9.4% / -3.9% |
| 2022, 23, 24, 25, 26 (%) | +18 +29 +34 +112 +40 | +20 +37 +49 +145 +74 | +22 +43 +57 +163 +87 |
| Tested at double costs / without 2025 | 36% / 31% | 49% / 45% | 56% / 52% |
| **Books also picked each January** (worst fall) | **35% (7%)** | **38% (8%)** | **41% (8%)** |
| Round 21's six measured again: planned / bad-case fall / half | 12.7% / 26% / under 0.1% | 17.1% / 35% / 0.3% | 19.5% / 40% / 0.9% |
| December 1 to 20, 2026, without the Flow Book (its file ends in November) | +0.8% | +1.6% | +2.0% |

- **Do not expect the tested figures.** The menu was chosen with these years in view. 150 random menus of the same shape make 30% a year in the middle at the aggressive size.
- **The honest proof** is letting the books be picked each January from the past, in four ways. With this round's changes that made 34% (steady) and 36% (aggressive) a year on average, against 28% and 33% with the old forms. The changes were better in three of the four ways.
- **Tested gain of the new accounts over round 21's six, one simulator:** +1.3 points a year (-0.2 to +2.8), +1.2 (-1.1 to +3.4) and -0.3 (-2.8 to +2.3). None is proven. At equal swings it is +2.0, +4.1 and +4.8, all with ranges above zero, but the changes were found on these same years.
- **The accounts need a monthly evening-out.** Paid monthly resets give the same result as my simulator's free daily ones (44.3, 60.8 and 68.9%).

**With the Nasdaq Day Book added (later):** steady 13.0% / 22%, aggressive 17.6% / 31%, moonshot 19.5% / 35%. At 16% of the money it needs an account of about $310,000 (moonshot, at 20%: $250,000).

## 3. Green days
Calendar days, weekends included, because crypto trades then. **"Expect" is the planned account. Tested figures carry hindsight.** Runs are the longest in three years: middle, and 1 in 20 in brackets.

| | Green days / weeks / months, expect | Tested | Worst day in 3 years, expect | Tested | Longest red run, expect: days / weeks / months | Tested |
|---|---|---|---|---|---|---|
| Steady | 53 / 60 / 67% | 59 / 71 / 80% | -2.1% (-17%) | -2.1% | 9 (11) / 5 (8) / 3 (5) | 8 / 4 / 4 |
| Steady, double costs | 51 / 56 / 60% | 57 / 68 / 73% | -2.1% (-17%) | -2.2% | 9 (11) / 6 (9) / 3 (6) | 8 / 4 / 5 |
| Aggressive | 54 / 59 / 67% | 59 / 69 / 81% | -2.5% (-22%) | -2.9% | 8 (10) / 5 (8) / 3 (5) | 8 / 5 / 5 |
| Aggressive, double costs | 52 / 56 / 60% | 58 / 66 / 80% | -2.5% (-22%) | -2.7% | 9 (11) / 6 (9) / 3 (6) | 8 / 5 / 5 |
| Moonshot | 54 / 59 / 66% | 59 / 67 / 85% | -2.9% (-25%) | -3.4% | 8 (11) / 5 (8) / 3 (5) | 8 / 5 / 2 |
| Moonshot, double costs | 52 / 56 / 60% | 58 / 64 / 78% | -2.9% (-25%) | -3.1% | 9 (11) / 6 (9) / 3 (6) | 8 / 5 / 5 |

- The bad worst day is a crypto crash or an exchange that fails.
- **The Green Days accounts are hardly greener.** Tested, they have 60 / 75 / 88% (greenest), 59 / 72 / 88% (balanced) and 59 / 73 / 88% (richest), and make 22, 28 and 40% a year against 44, 61 and 70% here. Their lab plans 7, 8 and 10%. More leverage hardly changes the share of green days; it only makes the red ones bigger.

## 4. Leverage from 1x up
| Crypto size | Total | Tested a year / worst fall / worst month | Planned | Bad-case fall / month | Chance of half: plan / half the edge | Positions per crypto dollar | Crypto money lost at the worst prices of 10 Oct 2025 |
|---|---|---|---|---|---|---|---|
| 1x | 1.0x | 44% / 9% / -2% | 13.3% | 25% / -17% | 0.0 / 0.1% | 1.2 | 26% |
| 1.5x | 1.18x | 52% / 9% / -3% | 15.8% | 29% / -20% | 0.1 / 0.4% | 1.9 | 39% |
| **2x** | **1.36x** | **61% / 10% / -3%** | **18.0%** | **35% / -25%** | **0.4 / 1.1%** | **2.5** | **52%** |
| 2.25x | 1.45x | 66% / 10% / -4% | 19.2% | 38% / -27% | 0.6 / 1.8% | 2.8 | 59% |
| 2.5x | 1.53x | 71% / 10% / -4% | 20.4% | 41% / -30% | 1.0 / 2.8% | 3.1 | 66% |
| 3x | 1.71x | 83% / 11% / -5% | 22.6% | 47% / -36% | 3.0 / 5.9% | 3.7 | 79% |
| 4x | 2.07x | 112% / 12% / -6% | 26.8% | 59% / -49% | 14 / 17% | 4.9 | all |
| 5x | 2.42x | 147% / 17% / -8% | 32.2% | 63% / -51% | 16 / 21% | 6.2 | all |

- **Stop at 2.25x in crypto.** Above that, positions pass 3 dollars per crypto dollar. If the edge is half of planned, going from 2x to 3x adds 0.9 points a year and makes losing half five times as likely.
- **US broker: 1.25x at most.** Filing Drift is over 75% invested on 18% of days. With small companies at 50% margin and 3x funds at 90%, the margin runs out on no day at 1x, 3% of days at 1.25x, 17% at 1.5x and 32% at 2x. If the broker asks 100% for small companies, even 1x fails on 15% of days.
- **IDX: no margin.** If the rupiah falls 20%, each account loses 5%.
- **Two crypto exchanges, half of each book on each.** If one fails, the account loses about 18%.
- **All coins at their worst price of 10 October 2025 at once:** -9%, -19%, -21% of the account. The tested accounts ended that day slightly up. Crash Net, which stood 53% down inside that day, is not in them. Where I tested it, it stayed at 1x and the 53% counted in the worst fall.
- **Volatility targeting did not help.** At 2x it gave 54 to 59% a year against 61%, with the same Sharpe.
- **Other weight rules did not either.** Tilting to books with the best past Sharpe plans 17.6% against 17.8%, with a bad-case fall of 33% instead of 35%. Equal money plans the same with a deeper fall (39%).

## 5. Harder cases (planned a year / bad-case fall / chance of losing half)
| | Steady | Aggressive | Moonshot |
|---|---|---|---|
| Crypto crash day every 5 years, not 10 | 11.6% / 29% / under 0.1% | 14.9% / 41% / 1.2% | 16.3% / 45% / 2.6% |
| Every crypto crash also starts a March 2020 in stocks | 12.5% / 27% / 0.1% | 17.2% / 37% / 0.8% | 19.0% / 41% / 1.7% |
| Flow Book earns nothing | 9.6% / 27% / 0.1% | 10.3% / 38% / 0.6% | 11.1% / 41% / 1.3% |
| Filing Drift earns cash only | 10.3% / 27% / 0.1% | 15.0% / 37% / 0.6% | 16.1% / 41% / 1.3% |
| No IWM hedge | 13.3% / 28% / 0.1% | 17.9% / 38% / 0.8% | 19.8% / 42% / 1.6% |
| Each book without its best year | 9.8% / 27% / 0.1% | 12.5% / 37% / 0.7% | 13.7% / 41% / 1.3% |

**Flow Book still carries the plan**, as in round 21. The two IDX books now move together at 0.67 a week, close to one bet.

## 6. How the plan is cut for luck
- **Planned return** of a book is the lowest of three: the past return shrunk for few years and for hindsight, the mean less 1.75 standard errors, and the number its reviewer says to expect. This is round 21's rule, unchanged.
- **Paths:** 8,000 of three years, in joint blocks of 42 days from 2016 to 2026. Each path draws its own uncertain mean.
- **Checks:** my file rebuilds round 21's corrected accounts exactly (48.0, 65.1 and 78.2%; falls 7.9, 9.7 and 9.5%). It then trades Flow Book v2's own 2022, where round 21 traded an older version: 47.6, 64.4 and 77.3%. Nonsense in place of later data leaves earlier January weights the same.
  Moving IDX a day earlier and the US a day later changes the return by 0.1 points. Other random seeds move the plan by up to 0.5 points.

**Where I left my own rules** (written at the top of `mix22.py` before any combination ran)
1. **No change clears my 0.5-point line at both sizes.** Filing Drift reaches it at 1x (0.4 at 2x), both leans in one at 2x (0.2 at 1x), the Vote Book and Neural Three never. I took the last two because they cost nothing and remove the luck of the start day.
2. **The moonshot rule pointed to another menu:** Leaders Five in place of the Vote Book plans 21.2% with a 40% bad case. Its figures have no review and its own lab calls them mostly luck, so I kept the six.
3. **Two fixes came after a first look.** Nine Books with the list looked good only because its file starts in 2022 and never saw March 2020. Crash Net's 53% first counted as money lost for good; it ended that day 3.4% down.

**Tries:** 264 account versions in `trials.csv`, plus 300 random menus. Steps 2 to 7 ran again after the dead companies were in.

## Not checked
- **This lab checked itself.** Nobody else has rebuilt it.
- Margin rates are round numbers from memory. Ask the broker before borrowing.
- Whether IWM can be borrowed, real opening-auction prices (the gain of fresh news needs them), taxes, market impact, and moving rupiah abroad.
- The hindsight factors, one crash day in ten years and the 1.5% yearly exchange failure are judgement. Crash losses are measured from positions for the lean books, Crowd Fade, Gate and Coin Picks, taken from earlier rounds for Flow Book, and guessed for the other coin books.
- `idx_dead` has no review of its own. The Vote Book and Neural Three figures here come from the reviewer of `idx_books_2`, who used its table.
- Crypto books in a March 2020: their days before 2022 are borrowed from 2024 to 2026.

## For the lead
- **Build in this order:** Filing Drift on fresh news; both leans in one account; the Vote Book one session sooner **with the 1% band**; Neural Three on five weekdays. The handover leaves out both leans in one and prefers Lean All Exchanges: inside an account it is the other way round (+0.5 against -0.5 points at 2x).
- **Quote round 21's accounts lower:** 12.7, 17.1 and 19.5% a year. Its moonshot at 1.5x in the US cannot be held.
- **Nasdaq Day Book on paper alone** at $100,000 is right. Inside an account it waits for size, or for a test with QQQ and SPY shares.
- **A slip of mine:** `p6.py` first imported round 21's `p5.py` by name and ran it, which rewrote three tables in `../round21/portfolio/`. They are byte for byte the committed ones; only the file dates changed. My script now has another name.
- **Files:** `accounts.json` (weights), `returns_steady.csv`, `returns_aggressive.csv`, `returns_moonshot.csv`, the same with `_later` (Nasdaq Day Book added) and `_rolling_menu` (books picked each January).
  Tables: `changes.csv`, `add_one.csv`, `menus.csv`, `leverage.csv`, `moonshot.csv`, `green.csv`, `old_new.csv`, `books.csv`, `same.csv`.
- **To rerun**, through `scripts/heavy.py`: `pairs_coin.py`, `pairs_idx.py`, `crash.py`, then `p1.py`, `p2.py`, `p3.py`, `jan22.py`, `p4.py`, `p7.py`, `limits.py`, `p6.py`, `trials.py`.
