# Review of the round 23 portfolio lab (25 December 2026)

**Verdict: WEAKER. The accounts rebuild to the last digit and they are better than round 22's, but the planned gain is about 4 points a year, not 5 to 7. Plan 17 / 21.5 / 23.5% a year, not 18.4 / 24.0 / 26.3%.**
The largest fault: the lab changed the track record of Flow Book between the old and the new accounts and does not say so.

Code in `../review_portfolio/`. Weights, yearly chain and plan rule come from the round 22 reviewer's own code; the three-year paths with bills, netted crash losses, day half and margin rule are mine. Nothing is imported from the lab's simulator. I read its code first, so this is not a blind rebuild.

## The claimed gain over round 22
Planned growth a year, steady / aggressive / moonshot. My paths give round 22's reviewed plan again (13.0 / 17.7 / 19.5), so nothing has to be lowered afterwards.

| | Lab | Corrected |
|---|---|---|
| Round 22, as reviewed | 13.0 / 17.6 / 19.5 | 13.0 / 17.7 / 19.5 |
| New, round 22's crash reading, no bills | 17.2 / 22.6 / 25.0 | 15.6 / 20.3 / 22.3 |
| **Gain, same reading** | +4.2 / +5.0 / +5.5 | **+2.7 / +2.6 / +2.9** |
| New, netted crash losses and bills | 18.4 / 24.0 / 26.3 | **16.9 / 21.7 / 23.6** |
| **Gain in all** | +5.4 / +6.4 / +6.8 | **+3.9 / +4.0 / +4.1** (3.2 to 4.8 by seed) |
| Tested gain at equal swings, 5 to 95% | +6.4 / +7.6 (six old books in its own series) | +4.1 (+1.1 to +7.2) / +5.4 (+2.3 to +8.5) / +5.2 (+1.8 to +8.8) |
| the same since 2023 | +4.6 / +5.8 (without bills) | +2.5 (-0.7 to +5.5) / +3.6 (+0.3 to +7.0) / +3.5 (-0.3 to +7.1) |

About 1.3 of the 4 points comes from the crash reading and the bills, not from better books.

## The three accounts, corrected (netted, with bills)
| | Steady | Aggressive | Moonshot |
|---|---|---|---|
| **Planned a year, middle (5% to 95%)** | **16.9% (4 to 32)** | **21.7% (3 to 44)** | **23.6% (2 to 49)** |
| **Worst fall in 3 years, middle / bad case (1 in 20)** | **9% / 20%** | **11% / 30%** | **13% / 34%** |
| **Chance of falling by half in 3 years** | **under 0.1%** | **under 0.1%** (0.0 to 0.1) | **0.2%** (0.1 to 0.2) |
| Chance of being down after 3 years | 2% | 3% | 3% |
| Lab, lowered by its own 0.3 / 0.5 / 0.5: planned / bad case | 18.4% / 19% | 24.0% / 29% | 26.3% / 32% |
| Round 22, same paths: planned / bad case / half | 13.0% / 25% / under 0.1% | 17.7% / 35% / 0.3% | 19.5% / 39% / 0.8% |
| Round 22's crash reading, no bills: bad case / half | 23% / under 0.1% | 33% / 0.2% | 36% / 0.4% |
| Double costs: planned / bad case / half | 10.3% / 24% / under 0.1% | 13.1% / 34% / 0.3% | 13.9% / 38% / 0.7% |
| Half the planned edge: planned / bad case / half | 8.9% / 25% / under 0.1% | 10.2% / 35% / 0.4% | 10.7% / 39% / 0.9% |
| Expect green days / weeks / months | 53 / 61 / 70% | 53 / 60 / 69% | 53 / 59 / 69% |
| Tested 2022 to Nov 2026: lab / my rebuild of it | 53.6 / 53.6% | 74.3 / 74.3% | 84.2 / 84.2% |
| **Tested, corrected** / worst fall / without 2025 | **49.5%** / 6.2% / 37.9% | **66.3%** / 6.9% / 51.2% | **74.6%** / 7.4% / 58.3% |

"Falling by half" is measured from the highest point. 8,000 paths for each of five seeds.

## What is wrong
1. **Flow Book was swapped for its hindsight form.** Round 22's accounts use the rolling form: its versions are chosen each January from earlier years. This round's file is the fixed average of all versions, which the round 19 review labels "hindsight" (43.5% a year against 34.3%).
   - By year 2022 to 2026: round 22's file +9, +27, +43, +63, +39; this round's **old** form +17, +59, +40, +57, +33. 2023 more than doubles without any new idea.
   - The fixed form is what trades on paper, so the lab did not pick a wrong book. But the discount for luck (0.75) was set for the rolling record, and the plan went from 16.7 to 19.1% a year.
   - The line "The simulator is round 22's, unchanged" is true of the account, not of this series. The lab's own row "the six books as they run, this round's engines" (13.7 / 18.7 / 20.7) already shows part of the jump; the verdict still compares with 13.0 / 17.6 / 19.5.
   - Repair: round 22's file plus the daily difference between new and old form, both from this round's simulator. Costs 0.4 / 1.0 / 1.1 points of plan.
2. **Netting Flow and Lean counts only with the trade size of 0.05, fixed with all years in view.** With the size picked each January (the coin reviewer's own file) netting adds -0.2 / -0.2 / -0.1 points at 1x, not +0.5 / +0.9. With 0.05 on the repaired series it adds +0.3 / +0.8 / +0.9. It protects against high costs; it does not add growth. Costs 0.5 / 1.0 / 1.1 points of plan. If you accept the fixed size, the plan is 17.3 / 22.7 / 24.7%.
3. **Small:** Lean, Vote Book and Neural Three from round 22's files plus the difference: 0.0 to 0.2. US Desk with the mean of its three hedge filters (-1.2 a year, its review) and Engine A with paid evening-out (-0.4, round 22's review): 0.2 / 0.2 / 0.3.

## One change at a time, on round 22's corrected accounts (points at the same bad-case fall)
| | Lab | Mine: steady / aggressive / moonshot |
|---|---|---|
| Nasdaq day half | +2.8 / +2.8 | +2.1 / +2.2 / +2.3 (1.1 to 3.3). In plain plan about +1.6 |
| US Desk for Filing Drift | +1.5 / +1.5 | **+1.6 / +1.6 / +2.1**: holds |
| Bills, against a netted account | +2.3 / +1.3 | +2.0 / +1.1 / +0.7: holds |
| Crash losses netted | +0.6 / +1.7 | +0.4 / +1.2 / +1.5: bookkeeping, as the lab says |
| Vote Book, Neural Three | +0.1 to +0.2 | 0.0 to +0.1 each: nothing |

## What I tried to break
| Attack | Result |
|---|---|
| Weights that saw the future | None. Random numbers in place of all later data leave every January's weights the same. My weights equal `accounts.json` to four digits |
| Returns not shrunk for luck | All are cut by the written rule and my code gives the same plans. The fault is what goes in (Flow Book), not the rule |
| Leverage costs | None missing. The moonshot pays 5.5% on the borrowed US part. The day half holds nothing overnight, so it pays no interest. Coin funding is inside the book returns (from their reviews) |
| Correlations in a crash | Every coin crash also starts a March 2020: 16.5 / 21.3 / 23.2%, bad case 22 / 32 / 36%. If IDX and US also lose 10% that same day: bad case **27 / 38 / 42%**, chance of half 0.0 / 0.9 / 1.5% (round 22 under the same test 33 / 44 / 48%) |
| The day half in a March 2020 | It made money then, and the plan leans on that. Switched off for those weeks: 16.4 / 21.3 / 23.2%, bad case 23 / 34 / 37% |
| Dates across markets | US a day later, IDX a day earlier, coins a day either way: at most 0.4 points of return and 1.0 of fall. No series is a day off its round 22 twin |
| Books counted twice | None. The desk replaces Filing Drift, bills count once. The two IDX books stay one bet (0.65 a week). No other pair is above 0.23 |
| Series against their reviewers' files | US Desk (before the two savings) and Neural Three equal them. The Vote Book uses the form decided at the last close, as its reviewer asked, so it differs from his main file |
| Room for the day half | 0.3% of days cut at 1x, 18% in the moonshot, as claimed. If the broker asks 100% for small companies: 30% and 53% of days, mean size 0.88 and 0.66 |
| Money on the exchanges | At 2x with 60% there, no day fails when the minute path of 10 October 2025 is used (crash review). At the worst prices of that day all at once, 12% of days since 2024 would lose all of it (9% at 2.25x with 70%). The paths include this |

## Harder cases (corrected: planned a year / bad-case fall / chance of losing half; base three seeds 16.9, 21.7, 23.7)
| | Steady | Aggressive | Moonshot |
|---|---|---|---|
| Coin crash every 5 years, not 10 | 15.5 / 23 / 0.0 | 19.0 / 35 / 0.3 | 20.6 / 39 / 0.7 |
| Coin crash 1.5 times as bad | 16.5 / 24 / 0.0 | 21.1 / 35 / 0.3 | 22.8 / 40 / 0.7 |
| the same, and the loss reaches the bills | 16.5 / 24 / 0.0 | 20.8 / 39 / 0.7 | 22.6 / 44 / 1.7 |
| Exchange fails 4% a year | 16.4 / 20 / 0.0 | 21.0 / 30 / 0.1 | 22.8 / 34 / 0.2 |
| Flow Book earns nothing | 13.4 / 21 / 0.0 | 14.0 / 32 / 0.1 | 14.9 / 36 / 0.3 |
| Flow Book cut for luck like the others (0.5) | 15.7 / 20 / 0.0 | 19.0 / 31 / 0.1 | 20.6 / 34 / 0.2 |
| Day half planned from 2023-26 only | 16.3 / 20 / 0.0 | 21.1 / 30 / 0.1 | 23.0 / 34 / 0.2 |
| Day half earns nothing | 14.9 / 21 / 0.0 | 19.7 / 31 / 0.1 | 21.7 / 35 / 0.2 |
| US Desk earns cash only | 13.3 / 22 / 0.0 | 18.1 / 32 / 0.1 | 19.2 / 36 / 0.4 |
| Both fail | 11.4 / 23 / 0.0 | 16.3 / 33 / 0.2 | 17.4 / 37 / 0.5 |
| Small companies only | 16.1 / 19 / 0.0 | 20.8 / 29 / 0.1 | 22.5 / 32 / 0.1 |

**If both new US pieces fail, the plan is 1.4 to 2.1 points below round 22, not "about round 22's level".** The fall is still smaller.

## What I would change
1. Quote **17, 21.5 and 23.5%**, and half the edge: 9, 10 and 11%. Say that the gain over round 22 is about 4 points, of which about 1.3 is the crash reading and bills.
2. Name Flow Book's track record in every table (rolling or fixed) and plan from the rolling one.
3. Sell netting as insurance against costs, not as growth.
4. Wire the day half and the desk first, as the lab says. They carry nearly all of the gain that is not crash reading or bills. The day half fades (2026 +2.6%), so its own keep rule matters most.
5. Aggressive is still the most I would run. The moonshot adds 2 points and has several times the chance of losing half (both small).

## Not checked
- **The books themselves.** I took the return files as given and did not rerun the coin, IDX or US simulators. The money in use at the US broker comes from the lab's patched desk.
- The two savings inside the desk (closing auction, TWM) in the desk itself: only Filing Drift had a review of them. Without them the plan stays within 0.3 points.
- **The netted account with January's sizes at double costs:** no file. I took the 1x series less the second round of costs of the fixed size.
- The judgements: discount factors, one coin crash in ten years, crash size from one day, 1.5% a year for a failing exchange.
- Real margin tables, whether a broker lets the day half run on this margin, whole shares, taxes, market impact, moving money, December 2026.
- The lab's table of books left out, its leverage table, the accounts with memecoins at 0.15%, and January's own choice between old and new forms.

Code: `own23.py` (accounts and paths), `corr.py` (corrected series), `a1.py` rebuild, `a2.py` Flow Book's forms, `a3.py` old against new, `a4.py` tested accounts and shifts, `a5.py` harder cases, `a6.py` final accounts. Outputs `out_a*.txt`. Run each from the project root through `scripts/heavy.py`.
