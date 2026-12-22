# Round 19, rescue_stocks: report (2026-12-22)

## Verdict
**The weak IDX rules can be rescued, but not by their patterns.** Pooled, ranked and given a slow exit they make 23.6% a year on the rolling chain.
A book with no pattern at all makes 21.3% with fewer tuned parts, so that one is the winner. **Every US stock idea is dead** on lists as they really were.

| Rolling chain 2008 to 2026-12-11, 1x, after costs | A year | Sharpe | Drawdown | 2x costs | Without best year | Tier |
|---|---|---|---|---|---|---|
| **IDX Trend State Book** | **21.3%** | **1.40** | 27% | 17.2% | 18.3% | **WIN** |
| IDX Rescue Book (weak rules pooled) | 23.6% | 1.41 | 29% | 18.9% | 19.2% | MOONSHOT |
| Half in each | 22.7% | 1.54 | 27% | not run | not run | |

Sharpe is not net of cash. Rupiah money-market rates averaged 5.7% (FRED, 2008 to 2026-11). Idle money (about a third) earns nothing here.

| Year | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Trend State % | -4 | 13 | 57 | 23 | 42 | 17 | 3 | -7 | 28 | 25 | 9 | 5 | 13 | 45 | 58 | 6 | 44 | 77 | -14 |
| Rescue % | -5 | 15 | 67 | 13 | 59 | 11 | 11 | -4 | 19 | 32 | 5 | 8 | 18 | 123 | 62 | 6 | 15 | 72 | -15 |

## Trend State Book, the rule
- **Candidate at a close:** over its 50-day average; 50-day over 200-day; up more than 25% in 252 sessions; Rp 1 bn+ a day (20-day mean); price Rp 60+;
  and over half of those liquid stocks are above their own 50-day average.
- **Rank** the day's candidates by residual momentum (250 to 10 sessions back, market removed, over 120-day residual volatility), by calmness (ATR%), or both.
- **Buy** at the next open into free slots (7, 10 or 15). Equal size, or scaled to a 3% ATR (at most 1.5x a slot). Skip opens at the upper limit.
- **Exit:** stop 3 ATR(14) under entry; then one of four slow exits (close under the 100-day average with a 250-session cap was picked most).
- **Each January** the 144 versions are scored by Sharpe on all earlier years; the best five trade the next year with a fifth of the money each.

## Luck checks (same exits, ranking, slots and costs; own yearly picks)
| | A year | Sharpe |
|---|---|---|
| Random stock, random day | 7.1% (11.3% with the Rescue Book's picks) | 0.57 |
| Random days in the same trend state, as many candidates as the rules (6 draws) | 14.8% (11.3 to 17.9) | 1.01 |
| The same with the breadth gate (6 draws) | 16.5% (14.7 to 18.0) | 1.19 |
| Equal-weight stocks at the book's volatility, no costs | 14.2% | 0.91 |
| IHSG held | 3.5% | 0.27 |

The ranking adds about 5 points a year over random picks in the same state. The state and the slow exit do most of the work.

## Stress
- **Delisted stocks included** (exchange files, 2023 to 2026-12-21): Trend State 22.9% a year, Sharpe 1.14 (11, 14, 96, -10). Rescue Book only 6.0%, about cash;
  that is why it is not a WIN. Its signals and mean trade match Yahoo's (+7.1% against +6.9%); which names filled the slots made the gap.
- **A fifth of the candidates missed at random:** 19.1 to 22.1% (Trend State). Rescue Book median about 21%.
- One session late 19.1%. Unsellable stocks booked at -90%: 20.8%. Without its ten best stocks 15.7%. Halves of the stock list 15.3% and 17.5%.
- **Rp 5 bn+ a day only: 12.6%, Sharpe 0.86.** The edge is in smaller stocks; this is a small-account strategy. The simulator has no market impact.
- Block bootstrap of three years: loss 2%, drawdown over 30% 3%, over 50% 0 of 2,000. This assumes the future looks like 2008 to 2026.
- `idx_check.py`: candidates and rankings rebuilt from cut data equal the full build at three dates.

## What could break it
- The trend-state facts come from earlier rounds that had read this history. The yearly choice cannot undo that. 2008-17 alone made 18.5%.
- 2025 made 77% and 2026 lost 14%. Win rate 39%, about 60 bars a trade: long dull stretches.
- Yahoo's opens for 2006 to 2014 copy the close, so fills there are a session late. Yahoo's list lacks stocks delisted before 2021-11.
- It shares the trend factor with 52w v10 (daily correlation 0.56 with the idx52w lab's leaders chain). Do not count both as separate edges.
- No candidate since 2026-09-24, so it would open nothing today.

## What is dead, with numbers
- **NASDAQ Gap Drift:** +2.56% a trade over SPY on today's Nasdaq-100, +0.82% on the list as it was (day t 1.7), -0.04% on the S&P 500, -1.10% on mid and small caps.
  The C grade is survivorship. Turned short and hedged: at best 1.7% a year. With 58,661 real earnings dates: no drift.
- **NASDAQ Oversold Reversal:** 70%+ wins, but +0.09% a trade over SPY on the S&P 500 (2017-26). It is a market bounce. As an index trade: 4 to 5% a year, Sharpe 0.3.
  Friday and Monday signals do beat Tuesday to Thursday in every list and era.
- **NASDAQ Harmonic:** -0.25% hedged over 20 days on the S&P 500. **Machine learning on 29 facts:** -4% a year alpha.
- US lists still miss members Yahoo no longer prices (S&P 500: 17% in 2017, 2% in 2026).

## Run
`idx_signals.py`, `idx_2.py`, `idx_final.py`, `idx_state.py`, `idx_state_rob.py`, `idx_check.py`. For the exchange files: `idx_official.py`, then the same with `IDX_SRC=_off`.
US: `get_universe.py`, `get_prices.py`, `get_cik.py`, `get_8k.py`, `us_*.py` (`us_ml.py` needs scikit-learn, not in the project environment).
3,539 versions counted in `trials.csv`.
