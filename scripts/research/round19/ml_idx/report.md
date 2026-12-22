# Round 19, machine learning on IDX: report (2026-12-22)

## Verdict
**One WIN, one MOONSHOT, for a Rp 100 m to Rp 1 bn account. At Rp 5 bn the edge shrinks to about 15% a year.**
- **WIN, Neural Rank Book:** small neural nets rank every tradable stock once a week and the book holds about ten. Rolling proof 2011 to
  2026-12-21, after costs: **33.7% a year, Sharpe 1.62, worst fall 29.7%**. In 2026 it made 18% while the IHSG lost 40%.
- **MOONSHOT, Neural Three:** the same score in three names. 56.7% a year, Sharpe 1.63, worst fall 46.8%.
- **Expect less live.** I moved from trees to neural nets after seeing trees on the same years. The chain from before that step (trees and linear ranks) made 19.7%
  (Sharpe 1.04). Other starting days, seeds and facts put the WIN between 24% and 38%. My guess for live is 20% to 30%.
- **It starts in cash.** Only 17% of stocks are above their 50-day average, and the book buys only above 40%. Its one holding on 21 December is BSSR.

## The rule
1. Universe: 20-day average value Rp 1 bn or more, price Rp 60 or more, traded on 90% of the last 20 sessions, 60 sessions of history.
2. Facts: 51 price and volume facts, each ranked within the day (momentum, distance to highs, averages, volatility, value, up-day share, sector strength,
   dividend yield), plus 8 limit-move, lock and sector facts in the tree models only, and 10 market facts in two of the net groups. List: `build.py`.
3. Six groups of four nets (32 and 16 units, 8 passes), trained each January on every fifth session since 2003 whose label had ended. Labels: log return over
   20, 60 and 120 sessions less the day's mean, and the return of a trade held until a 3 ATR trailing line or the 100-day average breaks.
4. Score = 75% mean rank of the six groups + 25% rank of 252-session return over 250-session volatility.
5. Every fifth session: sell what left the best 40, buy the best names not held until there are ten, 10% each, at the next open.
   Buy only while more than 40% of stocks are above their 50-day average; a shut gate does not force a sale. No stop, no target.
6. Each January the book's shape (3 to 20 names, weekly or monthly, trailing exit or not, gate) is chosen from earlier years only. The rule above is the 2027 pick.
   Neural Three's 2027 pick: three names, sell outside the best 12, no gate.

## Rolling proof by year, %, 1x, after costs
| | a year | Sharpe | fall | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **WIN** | 33.7 | 1.62 | 29.7 | 47 | 98 | 30 | 6 | -19 | 63 | 19 | 7 | 18 | 8 | 89 | 19 | 11 | 17 | 237 | 18 |
| costs doubled | 25.4 | 1.26 | 36.8 | 38 | 81 | 20 | -1 | -22 | 51 | 9 | 4 | 15 | 2 | 79 | 10 | 5 | 11 | 215 | 9 |
| one day late | 33.0 | 1.60 | 29.9 | 43 | 99 | 21 | 3 | -17 | 64 | 27 | 9 | 17 | 7 | 94 | 20 | 14 | 20 | 182 | 25 |
| **MOONSHOT** | 56.7 | 1.63 | 46.8 | 25 | 98 | 46 | 9 | -35 | 65 | 15 | -11 | 55 | 20 | 248 | 112 | 48 | 61 | 576 | 33 |
| costs doubled | 40.9 | 1.26 | 54.0 | 1 | 81 | 33 | -1 | -43 | 51 | 6 | -21 | 44 | 8 | 226 | 93 | 36 | 46 | 524 | 11 |
| Leaders book (lab idx52w) | 40.2 | 1.96 | 30.5 | 22 | 121 | 13 | 9 | -9 | 69 | 27 | 4 | 6 | 18 | 301 | 3 | 20 | 29 | 257 | 13 |
| **Half WIN, half leaders** | 37.5 | 2.03 | 26.0 | 34 | 110 | 22 | 8 | -14 | 67 | 24 | 6 | 12 | 13 | 177 | 11 | 16 | 23 | 250 | 17 |
| IHSG, price only | 2.1 | 0.21 | 46.3 | 3 | 13 | -1 | 22 | -12 | 15 | 20 | -3 | 2 | -5 | 10 | 4 | 6 | -3 | 22 | -40 |

Without its best year the WIN makes 25.6% a year, without 2021 and 2025 22.0%; the moonshot 41.9% and 33.1%. On 2020-26, the years that include dead stocks, the WIN makes
44.2%. December 2026 to the 21st: WIN +0.7%, moonshot -1.4%, IHSG -3.8%. Odds of a 50% fall from a peak within five years: 0.1% and 5.1%.

## Luck checks (same shapes, gates and costs; 20 random draws; 5th, 50th and 95th percentile a year)
| Names drawn from | WIN | MOONSHOT |
|---|---|---|
| Any tradable stock | -5.6 / -1.0 / 7.2 | -20.2 / -11.6 / -2.2 |
| Strongest fifth by plain strength | 6.8 / 12.4 / 20.8 | -11.3 / 2.4 / 15.9 |
| The model's own best fifth | 7.1 / 11.6 / 17.8 | -3.4 / 5.2 / 18.8 |
| Plain strength ranking, no model | 16.0 | 13.6 |

All tradable stocks held equally, no costs: 3.9% a year. Against the leaders book the WIN correlates 0.54 and adds 10.8% a year (t 2.7). All 432 books of the
second grid averaged make 34.0%, so the choice of shape is not the source; at double costs 5% of them make under 11.3%.

## What did not work
- **Exchange data adds nothing to the ranking.** With foreign flow, trade counts, ticket size and the monthly profit table, 9 of 11 models picked worse top tens in
  2021-26 (example: 5.4% against 6.8% excess over 60 sessions). The facts start in 2020-21, too short for trees.
- **Linear ranks on 20 to 60 sessions:** 9% to 15% a year. They pick quiet stocks, not winners.
- **Using the model inside the leaders list:** 45% to 49% a year against 52% for plain strength. The leaders rule does not need it.
- **Buying only when the forecast is above a level:** no steady gain; at the highest level the weekly books fell to 12% to 23%.
- **A Rp 10 bn a day floor for a Rp 5 bn account:** 12.8% a year with a 48% fall. The edge lives in smaller stocks.
- **Smoother scores and skipping cheap-tick stocks:** no gain. Selling everything in a bear market: lower return, same Sharpe or worse.

## Account size (WIN / MOONSHOT, % a year)
Rp 100 m 33.7 / 56.7; Rp 1 bn 31.1 / 35.6; Rp 5 bn 14.8 / 14.4; Rp 20 bn 6.1 / 2.4. A buy is at most 5% of a stock's daily value.

## What could break it
- **Few big winners.** On the latest rule 47% of trades win, the mean trade is +10.8% and the median -1.2%; without the best 5% of trades the mean is 3.0%.
  Never owning its best 10 names cuts that rule from 41.7% to 31.9% a year; best 20, to 21.2%.
- **No stop.** The worst trade lost 52%.
- **Seeds and facts.** Other seeds and training days: 26.0% (moonshot 41.3%, with a 59% fall). Without dividend and sector facts: 27.7% (moonshot 27.7%).
  The moonshot leans on its exact nets; the WIN much less.
- **Starting day.** Ten others gave the WIN 24.2% to 38.3%, the moonshot 40.2% to 56.3%.
- **Data.** Before 2020 only today's survivors are in, for training and test. Sector labels are today's. Most opens in 2006-14 copy the close; filling at the next close gives 32.9%.
- **Chained shapes.** Each year is cut from a book already running; a change of shape is charged 1.5%, not traded order by order.

## Checks
Facts rebuilt on data cut at six dates: 94,217 cells, 0 mismatches. The simulator gives 38.2% on a plain strength rule with a trailing exit, near the leaders lab. The numpy copy
of the nets equals scikit-learn's answers; a refit correlates 0.99 or better with the backtest's scores (thread order changes the last digits).
Tries: 2,853 rows in `trials.csv`: 74 model trainings and 2,674 books (1,728 of them cost or delay reruns), the rest choices and checks.

## Run it
`build.py`, `model.py`, `more.py`, `nn.py`, `nn_check.py`, `grid.py nbase 1 1` (also `nx2 2 1`, `nlate 1 2`), `roll4.py`, `final.py`, `hold.py`.
For paper: `live.py rank 2026` needs numpy only (weights in `out/nets_2026.npz`; `nets_2027.npz` is a preview, refit it in January with `live.py fit 2027`).
Training uses scikit-learn from `ml_crypto/data/pylib`, which is not in the project's environment. Prices come from `idx52w/data/panel.pkl`.
Series: `returns_neural_rank_book.csv`, `returns_neural_three.csv`.
