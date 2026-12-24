# Review of picks_idx: New Three

**Verdict: HOLDS as an order for the picks. The account figures needed one repair, and the corrected ones replace them.**

| Account, 2016 to 21 December 2026 | a year | Sharpe | worst fall | without 2025 | 2x costs | a day late | Rp 1 bn |
|---|---|---|---|---|---|---|---|
| lab | 15.7% | 1.35 | 18.6% | 10.5% | 11.2% | 13.5% | 10.5% |
| lab's code, share count repaired | **16.4%** | **1.83** | **19.8%** | 10.7% | 11.8% | 14.8% | 10.6% |
| my simulator, same scores, same versions | 15.9% | 1.77 | 19.2% | 10.2% | | | |
| my simulator, own choice of versions | 19.8% | 1.87 | 21.9% | 13.4% | 14.3% | 17.5% | 13.1% |
| same, learned scores refitted by me on the 24 facts | 16.8% | 1.73 | 18.8% | 10.9% | 12.1% | 15.0% | 11.7% |
| blind, before I read the code (own 24 facts, own forms, own account) | 22.4% | 1.36 | 26.0% | | | | |

Corrected years: 2016 19%, 2017 3, 2018 7, 2019 9, **2020 2 (lab: 24)**, 2021 30, 2022 14, 2023 9, 2024 11, 2025 92, 2026 4. Green days 54.8%, weeks 59.2%, months 68.2%, worst day -5.8%.
Daily returns: `returns_new_three_account_corrected.csv`, 2,645 sessions.

## The fault
`book.py` counts quoted shares and values them at the quoted price. That price changes scale in two places.
- **2 January 2020:** the table moves from Yahoo's split-adjusted prices to the exchange's own. 82 of 657 stocks change scale by over 20% (AKRA 790 to 3,900). The version "six 5%, 1 session, hold 20, no gate" held MTDL and booked +17.8% that day; repaired it is -0.3%.
- **Every later split or rights issue:** the holding lost most of its value on paper. BYAN 94,500 to 11,325 on 2 December 2022 was really +19.8%, PTRO 27,450 to 2,880 on 3 January 2025 was +5.1%. EMTK, HEAL and BBHI are the same.

The two errors nearly cancel in the yearly average, but not in the year 2020 or in the Sharpe. The repair keeps the holding in adjusted units (`e1.py`, four replacements in the lab's own function).
The picks, grades and hit rates use adjusted prices throughout and are not touched. The lab's side accounts are: always in the market 14.8% a year, Sharpe 0.98, fall 48% (lab 11.7%, 0.76, 39%); the app's three +3.3%, fall 57% (lab -1.5%, 70%).

## What I rebuilt
- **Results of a pick:** own fills, costs, locks and write-offs on the round 20 reviewer's panel. Correlation with the lab's 20-session results 0.996.
- **Picks, 2015 on, shipped order:** +4.1%, 53% up, middle result +0.9%, t 5.1 by month. With three refits of my own +3.9 to +4.2% and 52 to 53%. The lab's saved January choice on my results: +3.7%, 52.6% (claimed 4.0%, 53%).
- **Against the app's first three on my results:** +0.8% and 43% up. The gain is 3.4 points, t 4.4, and 3.0 points without 2025.
- **Grades, 2013 on:** A +4.0% (53% up), B +3.5% (51%), C +0.5% (44%), D -0.9% (39%), F -2.9% (35%). My refits give the same within 0.3 points. Grade A by year runs from 41% to 71%.
- **Future data:** none found. Training rows end 22 sessions before each January, the Vote Book's weights are holdings at the same close, versions are chosen on earlier years.
- **Fills:** at the day's average price instead of the open 18.2% against 19.8% a year in my account.
- **Luck:** random strong names under the same gate made 4.5% a year, best of 60 16.2% and Sharpe 1.27. Three random names from the strongest fifth: 0.0% in 20 sessions, best of 49 +1.5%.
- **Market share of the return:** beta 0.31 to the average liquid stock, which itself made 0.4% a year. The account is invested about a third of the time.
- **Rank forms chosen with hindsight:** with all 44 mixes of the lab's own list (704 versions) instead of the eight picked by hand, 18.7% against 19.8% a year. About one point.
- **27 November 2026 on:** new three -9.8% in 5 sessions, average stock -4.9%. As stated.

## What Rassam should know before it is wired
1. **It hardly beats the neural rank he already has.** The neural rank alone earns +3.4% in 20 sessions with 50% up. The new order adds 0.4 to 0.8 points, t 0.5 to 1.2, which is not proven. The clear gain is over the app's scan list.
2. **Corrected, the account is the same bet as the nine IDX books with the do-not-hold list:** 0.72 daily, 0.71 weekly (the lab had 0.68 and 0.69). Vote Book 0.69 and 0.70. No new paper account.
3. **A few stocks pay.** The best 25 of 1,307 stock-quarters hold 78% of the total; without them a pick earns +1.0%. With each result capped at +30% it is +1.7%.
4. **2025 made 92%.** The corrected account made 8.0% a year in 2016 to 2020 and 24.0% in 2021 to 2026.
5. **The vote score is ranked only among stocks a voter holds,** so its "best 5%" is far fewer names than 5% of the liquid stocks. The rule text does not say so. My blind version ranked it among all liquid stocks and used
   facts of my own: grade A had more rows (10,724) and was right 49% of the time. With the lab's vote definition and my own facts it was 51%. The 53% belongs to the exact recipe.
6. In `newrank.live` the neural score includes a quarter of one-year strength; the research table used the nets alone. In my test the two forms earn +3.5% and +3.4%, so I expect no harm.

## Not checked
The Vote Book's 44.5% a year, the live feed against the table, the 1,042 first appearances (on the shipped order I get 1,163 cases, +4.4%, 53% up; the lab's +2.6% is for the January choice), section 1 and 2 of the lab's report, and `models_2027.npz`.
Shared with the lab: the repaired price table and the round 19 and 20 reviewers' nets and voters. Some companies that died before 2020 have no price.

One slip of mine: `e1.py` first wrote two files into the lab's folder, because the lab's import replaces the path name. I moved both here at once; no lab file was changed.

Code: `b1.py` to `b4.py` blind; `c1.py`, `c2.py` gaps; `facts24.py` refits; `sim.py`, `acc.c`, `d1.py` to `d5.py` account; `e1.py` the repair; `e2.py`, `e3.py` rest. Run from the project root through `scripts/heavy.py`.
