# Lab costs_crypto: cheaper trading in the coin books that run (25 December 2026)

**Answer.** One rule helps nearly every daily coin book. A coin trades only when it is further from its target than its own gap, and then only to the edge of the gap:

`gap = 0.05 x (cost x size^2 / swing^2)^(1/3)`

Cost is one side's cost, size is today's target (at least half the book's average target), swing is the standard deviation of the last 30 daily returns (2% to 30%). A coin without a target is closed at once.
It needs no history and no yearly pick. A normal 1% position in a coin that moves 5% a day gets a gap of 0.20% of the account. `cost_gap.py` holds the function; it gives the simulator's positions on 300 days of two books.

**What it is worth.** Trading costs fall by 10 to 60%, in most books by a third to a half. At double costs seven books gain 2 to 6 points a year with 0.05 and 3 to 9 in the chain. At normal costs the gain is 3 to 4 points when memecoins cost 1% a side and **only about 0.8 when they cost 0.15%, which is what the paper accounts charge** and close to the 0.15 to 0.28% measured in round 22.

## 1. The proof: size of the gap chosen each January from OTHER books' earlier years
2023 to 2026, one simulator, points a year at the old form's swings, seven books side by side (Flow v2 with list, Flow Machine, ML Book, Winner Picker, Miner All, both leans, Gate Crowd). The old form is what runs today, with its band where it has one.

| | 2023 | 2024 | 2025 | 2026 | a year (t) |
|---|---|---|---|---|---|
| Memecoins 1%, 1x costs, chain | +5.4 | +3.0 | +3.0 | +3.3 | **+3.7 (2.3)** |
| the same, 2x costs | +9.7 | +7.8 | +9.7 | +8.3 | **+8.9 (5.6)** |
| Memecoins 0.15%, 1x, chain | +1.4 | +0.3 | +1.0 | +0.7 | **+0.8 (0.8)** |
| the same, 2x costs | +4.4 | +2.6 | +3.3 | +2.9 | **+3.3 (2.9)** |
| Fixed 0.05, memecoins 1%, 1x / 2x | | | | | +2.8 (4.1) / +6.0 (8.7) |
| Fixed 0.05, memecoins 0.15%, 1x / 2x | | | | | +0.8 (1.4) / +2.3 (4.1) |

The chain picks 0.10 to 0.13. I recommend 0.05: it was seen on all the data, but the result is flat from 0.04 to 0.10 and the smaller gap is the safer one where costs are low.

**Score used to choose.** The best past return picks far too wide gaps by luck (+0.9 a year, t 0.6). Saved cost is certain and the rest is noise, so I score correlation of held with wanted book x 0.75 x gross Sharpe, less cost over swing.

## 2. Book by book, whole test, fixed 0.05 (% a year / Sharpe)
| Book | Cost a year, memes 1% | 1x | 2x | Cost, memes 0.15% | 1x | 2x |
|---|---|---|---|---|---|---|
| Flow v2 with list (0.2% band today) | 7.1 to 4.8 | 41.2/2.40 to 41.9/2.51 | 31.5/1.93 to 35.2/2.17 | 4.2 to 3.2 | 45.1/2.59 to 43.9/2.59 | 39.2/2.31 to 39.3/2.37 |
| Big Money Lean | 11.4 to 6.1 | 38.9/1.56 to 43.9/1.75 | 23.9/1.06 to 35.4/1.47 | 5.9 to 3.6 | 46.7/1.81 to 47.2/1.84 | 38.4/1.55 to 42.1/1.68 |
| Lean with list | 11.6 to 6.2 | 42.9/1.67 to 48.4/1.87 | 27.3/1.17 to 39.5/1.59 | 6.0 to 3.6 | 51.1/1.92 to 52.0/1.97 | 42.4/1.66 to 46.6/1.80 |
| Lean on OKX's coins | 11.4 to 5.7 | 61.6/2.54 to 68.2/2.81 | 44.2/1.96 to 58.8/2.51 | 5.4 to 3.3 | 71.4/2.84 to 72.8/2.93 | 62.4/2.56 to 67.3/2.76 |
| Lean All Exchanges (cost band today) | 5.0 to 4.5 | 51.2/2.63 to 52.7/2.69 | 43.8/2.31 to 46.0/2.41 | 3.7 to 2.6 | 53.7/2.68 to 55.2/2.76 | 48.1/2.45 to 51.2/2.60 |
| Flow Machine | 8.5 to 5.1 | 27.5/1.65 to 30.1/1.81 | 17.1/1.10 to 23.6/1.48 | 5.2 to 3.5 | 31.8/1.86 to 31.9/1.89 | 25.1/1.53 to 27.4/1.67 |
| ML Book | 5.7 to 2.8 | 9.3/1.34 to 11.2/1.65 | 3.2/0.50 to 8.1/1.23 | 4.0 to 2.2 | 11.3/1.60 to 12.0/1.75 | 6.9/1.02 to 9.6/1.42 |
| Winner Picker | 5.2 to 2.1 | 23.4/1.67 to 24.6/1.81 | 17.2/1.28 to 22.0/1.64 | 3.3 to 1.5 | 25.7/1.81 to 25.3/1.84 | 21.6/1.56 to 23.4/1.72 |
| Miner All (0.2% band today) | 11.5 to 8.6 | 20.6/1.31 to 20.9/1.38 | 7.4/0.55 to 11.0/0.79 | 8.0 to 6.5 | 25.0/1.55 to 24.1/1.55 | 15.4/1.02 to 16.3/1.11 |
| Gate Crowd | 7.7 to 4.1 | 37.4/1.89 to 42.8/2.18 | 27.2/1.45 to 37.1/1.94 | 3.7 to 2.3 | 43.0/2.12 to 45.3/2.25 | 37.9/1.91 to 42.0/2.11 |
| Coin Pick Book, 2022-25 | 13.2 to 9.1 | 34.2/1.54 to 36.5/1.72 | 18.7/0.94 to 25.5/1.28 | 9.2 to 6.8 | 39.5/1.73 to 39.8/1.80 | 28.3/1.32 to 31.6/1.49 |

Flow v2 and Miner All gain nothing at paper costs. The levels carry the hindsight of the rounds that found the books; only the differences are this lab's finding.

## 3. Flow and both leans in one account (netted, with the gap)
56% Flow Book v2 with the list, 44% both leans, everything traded at 04:00 UTC. July 2024 to November 2026, chain, 1x: **54.8% a year, Sharpe 3.80, worst fall 4.9%**; 2x costs 51.6%, 3.62. The same two books as they trade today, summed in one account without a gap: 56.9%, 3.35, 6.3% and 43.4%, 2.69.
Gain at equal swings +6.2 (t 1.8) and +12.7 (t 3.6). Fixed 0.05: +4.6 (t 3.3), +9.0 (t 6.4). With memecoins at 0.15%: +1.4 (t 0.6), +4.0 (t 1.7).
By year +17, +62, +51 (half of 2024, 2025, 11 months of 2026); without 2025 50.0%. A day late 57.5%, Sharpe 3.49 (gap 0.05). Green 57% of days, 68% of weeks, 97% of months; worst day -2.3%.
Luck: the same weights on other coins, no costs: Sharpe 0.03 on average, best of 40 1.24, the account 4.01. Bitcoin at the same swings -0.1%. **Netting without the gap saves nothing here (-0.3)**; with it, it adds about 1.8 points over two separate accounts with the gap.
Not a new bet: 0.80 daily with both leans in one. Do not plan on 55%.

## 4. The six-book portfolio (round 22's planner, aggressive account, planned % a year at 1x / 2x costs)
| Crypto part | Memecoins 1% | Memecoins 0.15% |
|---|---|---|
| As the accounts really trade today (both leans without a band) | 19.1 / 7.8 | 20.5 / 12.0 |
| As round 22 planned it (leans with a band that no live account has) | 19.6 / 9.6 | 20.5 / 12.4 |
| Gap 0.05 | 19.7 / 10.9 | 20.4 / 13.2 |
| Gap 0.05 and one netted account | **20.0 / 11.9** | **20.6 / 13.8** |

Bad-case fall 33 to 34% in every 1x row; at 2x costs it goes from 40.0 to 37.4%. Steady account at 2x: 6.2 to 8.2. **So at normal costs the portfolio gains nothing that can be told from noise. What it buys is safety: if trading costs twice as much as we think, about 2 to 4 points a year of the plan survive that would have been lost.**
(Both coin books old and new come from my simulator, so the first level is not round 22's 17.7 / 9.7.)

## 5. Attacks
- **Books that took no part in finding the rule:** round 17's Flow Book +4.5 (t 3.6), Coin Pick Book +3.7 (t 3.2), Lean on OKX's coins +6.6 (t 2.9, gap 0.075), Crowd Fade +2.6 over its live band, Trend Book +0.4. **Fresh dates:** Flow v2 from October 2020 to December 2021 **-3.5 (t -1.5)**. When the edge is huge, waiting costs more than it saves.
- **Luck:** the same gaps dealt to other coins of the day get about a third of the gain. Random skips that pay the same cost lose 3 to 21 points.
- **Start day:** 40 different ones, size 0.075; all eight books gain on every one (Winner Picker least, +0.1 to +1.6). In this check and the luck check Miner All was compared with no band at all; against its live band its gain is +1.4 (t 1.1) at 1x and +4.1 (t 3.3) at 2x from 2023.
- **Which part matters:** to the edge beats to the target in all ten families. Leaving out the coin's cost or swing costs about 1 point. 20, 30 or 60 days of swing are the same.
- **Hedge:** held positions are 92 to 98% of the wanted ones. Net exposure moves by 1.5 points; Winner Picker becomes 3% net long.
- Round 22's cost band (0.1% x cost / 0.15%, to the target) is as good for the leans alone (+6.3 against about +5), worse for the others.

## 6. What does not help
- **Another hour of the day:** 23 hours, five books. 01:00 +0.3 points, all others -0.2 to -1.8. Lean: 10:00 to 13:00 +0.5 to +1.9, evenings -4; noise.
- **Moving a part of the way each day:** at best +1.4 at 1x. **Smoothing the target first:** worse than the gap alone.
- **Resting orders for 4 hours on top of the gap:** +0.8 to +1.2 a year (memecoins 0.15%) when a trade 5 bps through the order fills it, -1.0 to -1.5 when it has to go 20 bps through. Undecided, not claimed.

## 7. Weak spots, tier, live source
- The gain at 1x hangs on the memecoin cost. The formula was found on all years; only its size, and in an earlier step its family, was chosen from the past.
- Tier: the gap **WIN** as a change (positive at 2x and in each year on average; at 0.15% memecoins the 1x gain is not proven). The netted account **MOONSHOT** (2.4 years, and OKX's half was picked after seeing them).
- Live source: nothing new. Target, held weight, cost and 30 daily closes are already in every book. Wire it where `flow_book.trade_to` gets its weights (`flow_v2.band`, `lean_all.rebalance` and `miner_all.orders` have their own).
- 535 ways of trading, 6,138 rows in `trials.csv`. Code order: `build.py`, `b1_px.py`, `a2` to `a6`, `d1`, `d2`, `e1`, `f1`, `h1`, `g0`, `g1`, `c1`, `p1`, `z1`, `z2`. Returns: `returns_*.csv` (chain), `data/fixed005_*.csv` (0.05).
