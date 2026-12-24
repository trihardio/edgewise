# Lab picks_idx: the IDX stock picks he sees every day

**Result.** The app's first three liquid picks of a day earned +0.9% in the next 20 sessions after costs and rose 43.5% of the time (2015 to 2026). The new ranking earned +4.0% and 53%, difference 3.1 points
(t 4.1), with its form chosen each January on earlier results only. It is no 99%: the best grade is right 53 times in 100. Nothing earns over 5 sessions. **In the last month the new rank lost more than the old list.**

## 1. What he was shown (27 November to 23 December 2026, bought at the next open, after costs)
| | picks | up | average | in R | random liquid stock, same days |
|---|---|---|---|---|---|
| Swing picks, 5 sessions | 162 | 28% | -2.4% | -0.17 | -4.5% |
| Swing picks, 10 sessions | 97 | 33% | -2.9% | -0.23 | -8.3% |
| Grade A / B / C, 5 sessions | 8 / 108 / 44 | 38 / 22 / 43% | 0.0 / -3.3 / -0.8% | 0.03 / -0.24 / -0.02 | |
| Intraday, sold at the close | 128 | 26% | -1.9% | -0.29 | -2.1% |
| Screener journal, 130 of 135 lines settled from prices | 130 | 59% | | +0.08 | |

Eighteen sessions in one falling market: a record, not proof. Only 3 swing picks had their entry fired. The journal looks better in the app (+0.33 R, 69% won): `learn._walk` buys at the close of the signal bar and charges nothing.

## 2. What the same scan earned since 2010 (`replay.py`; 300 random rows equal the app's own code)
20 sessions, liquid stocks, after costs. Every liquid stock: 39% up, -1.4% (2013 on).
| Group | up | average | plan R |
|---|---|---|---|
| Grade A / B / C / D / F | 47 / 44 / 45 / 44 / 45% | +3.3 / +0.9 / -0.2 / +0.2 / +1.1% | 0.38 / 0.27 / 0.24 / -0.03 / -0.03 |
| Entry fired / still setting up | 49 / 44% | +4.0 / +0.3% | 0.6 / 0.2 |
| Share of stocks over their 50-day line: under 30, 30-40, 40-50, 50-60, over 60% | 42 / 40 / 44 / 50 / 45% | -0.9 / -1.3 / +0.2 / +3.0 / +1.8% | 0.14 / 0.09 / 0.22 / 0.44 / 0.31 |
| Report in the worst fifth / not (2020 on) | 38 / 43% | -1.7 / +1.0% | 0.00 / 0.33 |
| On the do-not-hold list / not (2020 on) | 41 / 42% | -0.8 / +0.8% | -0.06 / 0.31 |


By setup (fired, liquid; the rule files were built on these same years, so the figures flatter):
| Setup | fired: up, average, plan R | still setting up: up, average |
|---|---|---|
| Recovery Leaders | 57%, +8.5%, 1.12 | 54%, +3.0% |
| 52-Week High Hold | 49%, +3.7%, 0.33 | 43%, +0.2% |
| Turtle Breakout | 49%, +2.3%, 0.34 | 56%, +3.6% |
| Near-High Squeeze (88 cases) | 48%, +2.7%, 0.67 | 47%, +2.1% |
| Elliott Wave 3 | 44%, +2.0%, 0.59 | 38%, -3.3% |
| 52-Week High Hold Alt | 44%, +1.4%, -0.11 | 44%, 0.0% |
| Calm Uptrend | 42%, +0.8%, 0.30 | 39%, -1.8% |
| Foreign Accumulation | 35%, -1.4%, -0.10 | 48%, +1.1% |

Nine of ten picks shown have not fired. Of the six chart checks relative strength helps (+1.7 points a month, t 5.5) and trend helps (+1.2, t 2.9); "near a level" hurts (-0.8, t -2.6). All setups: `grades.csv`.

## 3. The new ranking (`newrank.py`)
Six scores for each liquid stock (Rp 1 bn a day, Rp 60 or more): the neural rank, the weight the Vote Book's voters give it, and four boosted-tree scores on 24 facts from daily bars and foreign buying, refitted each January.
Order = how many of the six put the stock in the day's best 5%; ties by their average.

Three a day, 20 sessions, average by year:
| | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| new, form chosen each January | -1.2 | 5.4 | 0.9 | 7.3 | -0.9 | 0.7 | 6.0 | 3.4 | 3.8 | 1.6 | 16.8 | 3.9 |
| the app's first three | -1.0 | 4.1 | 3.6 | -0.8 | -1.1 | 1.1 | 5.0 | -2.3 | -0.3 | 0.1 | 6.5 | -5.3 |

- 5 sessions +0.1% (app -0.8%), 10 sessions +1.6% (app -0.1%), 20 sessions +4.0%. At 2x costs +2.5%. Without 2025 +2.8%. A day late +3.7% (shipped form).
- Luck (shipped form, 2013 on): ranks dealt to other stocks -1.1%, best of 200 +0.2%. Random names among the strongest fifth +0.1%, best of 200 +2.4%.
- A name on its first day on the list earns +2.6% (50% up, 1,042 cases), a name that stays +4.1%.
- Used only to sort the app's own list, it earns +2.1% (48% up). Most of the gain comes from stocks the scan never shows.
- Bad reports and the do-not-hold list add nothing once this rank chooses (+4.1% with, +4.0% without).

## 4. The honest chance beside a pick (`chance.json`, 2013 to 2026, after costs)
| New grade | scores that agree | up in 5 / 10 / 20 sessions | worst and best year | average, 20 | middle result | average win / loss |
|---|---|---|---|---|---|---|
| A | 4 or more | 45 / 50 / 53% | 42 to 73% | +4.3% | +0.9% | +18.8 / -12.1% |
| B | 3 | 43 / 48 / 51% | 46 to 65% | +3.3% | +0.4% | +18.5 / -12.8% |
| C | 1 or 2 | 38 / 42 / 44% | 35 to 51% | +0.6% | -1.4% | +16.0 / -11.4% |
| D | none | 34 / 37 / 39% | 33 to 49% | -0.9% | -2.2% | +11.7 / -9.1% |
| F | none, and low learned score | 32 / 34 / 35% | 28 to 46% | -2.9% | -3.8% | +13.9 / -12.0% |

Grade A or B with the app's own entry fired: 59% up, +7.8%, but only 998 stock-days (482 stock-months). A beat D in 11 of 11 years. The hit rate told each January missed the next year's by 5 points on average, 8 for grade A. A chance per stock instead of per grade failed (told 55-60%, was 47%): show the grade's record, nothing finer.

## 5. As money (`persist.py`, `proof.py`): twenty names of 5%, whole lots, one tick a side, locks, a dead stock sold at half
128 versions (8 rank forms, 4 smoothings, hold 20 or 40 sessions, buy only when 40% of stocks are over their 50-day line or always); the 15 best by Sharpe of earlier years are kept each January.
| 2016 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|
| 19% | 3 | 7 | 8 | 24 | 27 | 3 | 6 | 7 | 82 | 4 |

15.7% a year at 1x, Sharpe 1.35, worst fall 18.6%, green days 53%, weeks 58%, months 65%, worst day -6.3%. 2x costs 11.2%, a day late 13.5%, without 2025 10.5%, Rp 1 bn 10.5%, 1 to 128 versions kept 12.4 to 18.9%.
Random strong names under the same gate 2.6% a year, best of 20 8.9%; IHSG 1.1% without dividends. Always in the market with 20-session holds only: 11.7% a year, Sharpe 0.76, fall 39%, 2.7% at 2x costs; the app's three that way: -1.5%, fall 70%.

**Sameness.** 0.68 with the nine IDX books with the do-not-hold list, 0.53 with the Vote Book. On the same table and days the Vote Book made 44.5% a year at Sharpe 2.64; half and half gives 2.26. So this is no new paper account: it is a
better order for the picks he looks at.

## 6. What could break it
- **It just lost.** 11 days from 27 November: new three -9.8% in 5 sessions, the Brief's first three -2.0%, the average liquid stock -5.0%. None of his Brief picks in that month had a new grade A or B.
- **A few stocks pay.** 25 of 1,477 stock-quarters carry 2.8 of the 4.0 points. With every result cut at +30% it is +1.8% against -0.9% for the app.
- **The exact three are soft.** With another refit of the same models 4 of 9 names stayed among the first three (three sessions). Trust the grade, not the place.
- 5,800 versions were tried, and the eight rank forms of section 5 were picked after seeing the second grid. A few companies that died before 2020 have no price.
- Ticks before 2020 are measured on split-adjusted prices.

## 7. Wiring
- `newrank.live(session)` reads the app's own feeds: Yahoo bars, the exchange's daily summary, the neural nets, the Vote Book's voters. Its facts match the research table (score correlation 0.995 or more on two sessions, `agree_facts.py`).
  The voters exist live from 22 December 2026, so the whole live rank could not be compared with the table on an older day; with the table's voters the vote counts agree for 83 to 87% of stocks, the rest is the different refit.
- Take `newrank.py`, `chance.json` and `models_2027.npz` (git ignores `.npz` here: copy it to `config/round22/`). Refit each January: `lean.py models <year>`.
- Suggested: put grade, hit rate, average win and loss beside each pick; open with grades A and B from the whole market; mark F "do not buy"; stop showing intraday picks as buys (-0.2 to -0.7 R in 150,000 replayed hourly signals).

**Tier: WIN for the ranking, with the last month against it. Not a new account.** Versions tried: 5,797 (`trials.csv`).
