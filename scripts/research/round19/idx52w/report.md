# Round 19, IDX 52-week lab: report (2026-12-22)

## Verdict
**One WIN, one MOONSHOT. The win replaces the 52-week entry, it does not patch it.** Holding the ten steadiest winners near their year high, and
refilling a slot the day it empties, made **40.2% a year from 2011 to 2026-12-21** after costs (Sharpe 1.96, worst fall 30.5%), with settings
chosen each January from earlier years only. v10 on the same stocks and days made 14.8% (Sharpe 1.05).
Expect less than 40% live. Two years, 2021 and 2025, carry much of it: without them it is 21.6% a year. **It is falling right now: -10.3% in
December 2026**, -5.0% on 14 to 21 December, the only days no earlier round had read, while the IHSG was flat.

## Why it beats v10
v10 waits for a fresh breakout from a base, so it is 36% invested and gets about 48 trades a year. The leaders book buys any stock that is already
strong and near its high whenever there is room, and is about 67% invested. Same exit idea: a trailing line 3 ATR under the 22-session high.

## The rule for paper (what the yearly choice picks for 2027)
1. Stocks trading Rp 1 bn a day or more (20-session average), price Rp 60 or more, traded on 90% of the last 20 sessions, listed 60 sessions.
2. Strength = 252-session return divided by the 250-session volatility of daily returns. Keep the top tenth of those stocks.
3. 50-day average above the 200-day, close above the 50-day, close within 5% of the highest close of 250 sessions, up less than 20% in 5 sessions.
4. New buys only while more than 40% of all stocks are above their 50-day average. A shut gate does not force a sale.
5. Next open: buy the strongest first until 10 are held, 10% of equity each. Skip an open at the upper limit. At most 5% of a stock's daily value.
6. Sell at the next open after a close more than 2.5 ATR(22) under the highest close of 22 sessions, or under the 100-day average. A stop sits 5 ATR(14)
   under the entry. No target, no time limit.

## Rolling proof by year, %, 1x, after costs
| | a year | Sharpe | worst fall | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **All 4,968 versions, average of the past best 40** | 40.2 | 1.96 | 30.5 | 22 | 121 | 13 | 9 | -9 | 69 | 27 | 4 | 6 | 18 | 301 | 3 | 20 | 29 | 257 | 13 |
| One plain rule a year (grid 4) | 41.9 | 2.02 | 23.4 | 18 | 84 | 13 | 8 | -3 | 82 | 26 | 6 | 8 | 11 | 385 | 15 | 20 | 35 | 193 | 31 |
| First leaders grid only, written before any leaders result | 32.3 | 1.67 | 30.7 | 20 | 89 | 6 | 13 | -8 | 75 | 30 | 23 | 0 | 14 | 227 | -6 | 3 | 26 | 195 | -9 |
| Costs doubled, best 40 of grid 4 | 29.7 | 1.50 | 37.3 | 11 | 102 | 2 | 0 | -16 | 51 | 16 | 13 | 1 | 17 | 185 | -4 | 17 | 25 | 247 | 0 |
| Orders one session late, best 40 of grid 4 | 39.8 | 1.98 | 25.6 | 20 | 111 | 18 | 8 | -7 | 74 | 22 | 4 | 2 | 14 | 284 | 8 | 20 | 35 | 201 | 30 |
| MOONSHOT: 5 names, half a slice added at +1R | 56.7 | 1.79 | 36.7 | 17 | 188 | 1 | 14 | -19 | 105 | 2 | 40 | -2 | 32 | 532 | 49 | 37 | 47 | 338 | 26 |
| v10 as it is | 14.8 | 1.05 | 27.2 | -7 | 20 | -2 | -13 | 1 | 19 | 26 | 4 | -5 | 9 | 166 | 9 | -2 | 11 | 105 | -10 |
| IHSG, price only | 2.2 | 0.21 | 46.3 | 3 | 13 | -1 | 22 | -12 | 15 | 20 | -3 | 2 | -5 | 10 | 4 | 6 | -3 | 22 | -40 |

Headline series: 30.7% a year without its best year; 23.8% in 2011-20; 73.1% in 2021-26, the years that include dead stocks.
Odds from its own days, five years ahead: 0.2% ever 50% under a peak. For the moonshot: 4.9%, and 12.6% at double costs, where it made 34.0% with a 50.9% fall.

## Luck checks (same exits, gate, costs and slots; 25 random draws each; 2011-26)
| Names drawn from | median a year | 95th percentile |
|---|---|---|
| The rule's own list, random order | 43.6% | 47.4% |
| Uptrend and near the high, any strength | 19.9% | 26.5% |
| Any stock in an uptrend | 10.9% | 17.1% |
| Any tradable stock | -1.5% | 6.9% |
| Strong stocks far from the high | -4.1% | -1.2% |

Holding the whole tier, no costs: 3.5%, Sharpe 0.27, so 40% beats it at any volatility. Random names lose money on the same fills, so the exits and fills are not making the profit.
All 1,440 versions of grid 4 have a Sharpe above 1 over 2006-26, also when one session late, and 99% do at double costs. No lucky corner.

## Tried on the way
- **Patching v10, Alt and Calm: small gain.** 480 versions chosen yearly made 19.6%, Sharpe 1.03, worst fall 41.9%. Re-entries, a strength filter, bigger risk and slower exits are all in there.
- **Slower exits: dead.** Median Sharpe 1.09 with the 3 ATR line, 0.86 with a 200-day exit.
- **Concentration: more return, not more quality.** 5 names against 10: 45% against 39% a year, Sharpe 1.60 against 1.76 (medians, grid 4).
- **Pyramiding: the same.** Sharpe 1.68 against 1.73.
- **Selling everything when breadth breaks: dead.** 13% against 26% a year.
- **Ranking by residual momentum: worse** than by steady momentum, Sharpe 1.82 against 1.91.
- **Parking idle cash in thirds of gold, dollars and bills: no gain** (40.3% against 40.2%) at 0.3% a move. Gold alone added about 6 points a year on grid 4, but mostly since 2020, and turned 2026 from +13% to -17%.
- **Cutting size when the book is volatile: no gain**, Sharpe 1.94 against 1.96.
- **Mix with F2** (2021-04 to 2026-12-11, one fixed leaders rule seen on those years): days correlate 0.25. Half and half cut the worst fall from 24.7% to 17.7%.

## What could break it
- **Few big winners.** On the fixed rule the average trade made 11.5%, but 1.7% without the best 5% of trades; 41% win. Without its ten best names it made 29.0% a year, without twenty 20.5%.
- **Hindsight in the idea.** Settings were chosen forward, but I designed later grids after seeing earlier ones over all years. The first-grid row (32.3%) is the fairer guess.
- **Account size.** The fixed rule made 50.9% at Rp 100 m, 48.4% at Rp 1 bn, 27.6% at Rp 5 bn, 13.1% at Rp 20 bn. Results are for a steady Rp 100 m account.
- **Hot small caps.** Suspensions are in (no trade, no sale) and a stock dead for 60 sessions is halved, but the exchange's warnings and its call-auction board are not modelled.
- **One path swings.** In 2026 the 1,440 versions of grid 4 made -33% to +41% (5th to 95th percentile), median -2%. Judge it over a year, not a month.
- **Data.** Before 2020 only today's survivors are in. In 2020-26 survivors alone gave 76.8% a year against 78.5% with dead names, so that bias looks small. Most opens in 2006-14 copy the close, and 2 to 15% of opens after 2020 are estimated.

## Checks
The simulator repeats round 18's v10 (30.35% and Sharpe 1.62 both ways). Inputs rebuilt on data cut at six dates: 0 mismatches. While held in 2020-26, no daily move broke the 35% limit.
Tries: 4,968 versions, plus 2,880 reruns for cost and delay, 53 one-change tests on four books, and about 60 ways of choosing and parking. All in `trials.csv` but the last group.

## Run it
`build.py`, `cache.py`, `grid1.py` to `grid4.py` (`grid4.py g4 1 0`, `g4k2 2 0`, `g4lag 1 1`), `c3.py`, `roll.py`, `luck.py`, `final.py`, `causal.py`. Needs the price files in `data/` (gold, IHSG, ECB, rupiah rate).
Series: `returns_leaders_rolling.csv` (headline), `returns_leaders_single_rule.csv`, `returns_leaders_five_pyramid.csv`.
