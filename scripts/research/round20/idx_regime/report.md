# Round 20, lab idx_regime: when to be in IDX at all (2026-12-23)

## Verdict
**No survivor. The regime is real, but no switch earned enough to pay for its own trading.** 15,429 versions in 23 families.
- The IDX books of round 19 already contain the switch: they buy only stocks in an uptrend and go to cash one stock at a time. Adding a market switch on top gave no gain.
- As its own book on IHSG, LQ45-size or second-tier names, the best rolling chain made 5.6% a year in the real engine, against 9.5% for the same stocks held and about 4% for cash.
- It does beat the 200-day average and the 40% breadth rule on worst fall. A smaller fixed position does that better and for free.

## What was built
- **A regime score.** Smoothed breadth, share above the 200-day, new highs less new lows, IHSG against its 200-day, 60-day change of the Indonesian 10-year yield,
  its spread over the US, 60-day change of the rupiah, IHSG volatility. Each is ranked against its own past three years and averaged. On above 0.6 of its own three-year rank, off below 0.4.
- **533 single states** from price, breadth, stress, foreign flow (2020 on), rupiah and Asian currencies, Indonesian yields, coal, palm oil, nickel, copper, EM funds, credit, VIX, calendar.
- **New data:** daily Indonesian 10-year and 2-year yields since 2006 from AsianBondsOnline (ADB), a free public CSV. No earlier round had them. Used two business days late.
- Clock: decided at Jakarta's close with US data of the same date, traded at the next session, earning from the one after. Books pay 0.7% a side, baskets 0.6 to 0.8%.

## The regime is real (four-book mix, 2011-26, before switching costs, state two sessions old)
| Fifth of the measure | worst | 2 | 3 | 4 | best |
|---|---|---|---|---|---|
| Share of stocks above their 50-day average | 3% a year | 21 | 23 | 37 | 63 |
| Fall in the 10-year yield over 60 days | 15% | 17 | 35 | 27 | 52 |
| Leaders book by the full score | 12% | 14 | 21 | 52 | 87 |

Stocks that rose most in 20 days made 1.7% a week before costs in the best fifth (t 5.8, both halves of the years) and nothing in the worst two.

## But a switch does not add (rolling chains, after costs)
| On the four IDX books, 2011-26 | A year | Sharpe | Worst fall |
|---|---|---|---|
| Books alone | 30.0% | 2.01 | 19.6% |
| 200-day average, on/off, floor chosen yearly | 24.4% | 1.81 | 23.7% |
| Breadth 40%, on/off, the same | 18.9% | 1.49 | 28.0% |
| Regime score, off-money in rupiah cash | 22.3% | 2.02 | 16.9% |
| Regime score, off-money half SPY, half gold | 28.4% | 2.10 | 20.8% |
| **Fixed 60% books, 40% SPY and gold, monthly** (not a rolling choice) | 24.4% | 2.28 (over cash 1.90, books alone 1.74) | 14.8% |

| Leaders rule, gate on new buys, chain 2011-26 | A year | Sharpe | Worst fall |
|---|---|---|---|
| No gate at all | 45.1% | 1.97 | 30.6% |
| Breadth 40% (what trades on paper) | 38.9% | 1.98 | 30.9% |
| 200-day average | 36.8% | 1.97 | 29.4% |
| Regime score | 31.8% | 1.97 | 24.1% |

Same Sharpe four times: the gates only change how much is invested. Sizing new buys by the score gave 38.7%, Sharpe 2.13, against 42.4%, 2.02 flat: too small to act on.

| Wide basket, ranks 46 to 145 by value, real engine, 2009-26 | A year | Sharpe | Worst fall |
|---|---|---|---|
| Bought and held | 9.5% | 0.62 | 51.8% |
| Regime score, yearly choice | 5.6% (3.3% at 2x costs) | 0.58 | 35.1% |
| 200-day average | 5.9% | 0.52 | 50.3% |
| Breadth 40% | -0.2% | 0.05 | 63.2% |

A rougher daily-return version of this showed 7.9%, Sharpe 0.78, fall 24.5%, and passed the WIN tests. The real engine took it away, so it is not claimed.

By year, regime score on that basket, %: 09 +13, 10 +36, 11 +2, 12 -1, 13 +10, 14 +2, 15 -14, 16 +35, 17 -4, 18 +5, 19 -3, 20 +44, 21 +5, 22 -18, 23 -7, 24 +1, 25 +44, 26 -19.

## Luck check
The score slid to the wrong dates (500 times): on second-tier stocks 0.8% of slides had a better Sharpe, on the IHSG 3.6%, on the books 1.0%. So the timing is not luck. It is just smaller than its cost.

## Other things that failed
- **Yearly vote of the best past states:** IHSG 0.7 to 3.5% a year, below cash. **Ridge, pair products, nearest days:** at best equal to holding, mostly worse; forecasts had no or negative correlation with the next 20 days on index baskets.
- **EIDO** long/flat or long/short at 0.1% a side: best Sharpe of 533 states 0.37, no link between early and late years. As a hedge for the books: Sharpe 2.02 to 2.09 if always on, no better with a switch.
- **Buying the rebound** after breadth washes out: 6 to 52 events, median kind loses; the best equals random days.
- **Veto on new buys when yields rise or the rupiah falls:** since 2020 strong breadth with either of them earned the ungated leaders -9% a year against +114% without. Inside the engine it did not help: with the breadth gate, median Sharpe 1.84 with a veto and 1.94 without. About 40 spells since 2008; before 2014 the effect was absent.
- **Nine Asian country funds by their own yields and currencies:** best 6.5% a year against 6.1% held. **Rupiah bond trend:** 0.33 over cash. **Trailing line by regime, follow-through of new highs, foreign-flow gates:** below the plain rule.

## Useful anyway
1. **Do not add an index switch to the IDX books, and do not force sales.** A shut gate costs little and saves little.
2. **Idle rupiah should sit in a money-market fund.** At 80% of the policy rate less a point, the plain leaders rule goes from 46.5% to 48.8% a year and its worst fall from 28.5% to 25.7%. Dollars, SPY and gold as parking were worse on Sharpe.
3. **Old house rules (59,287 signals, one common exit):** per entry day +0.46R with the IHSG above its 200-day average, +0.05R below. The simple gate is enough; the score did not beat it. Before 2020 this list holds survivors only, so the levels are flattered.
4. **Today every switch is off.** The score is at the 9th percentile of three years; smoothed breadth is too, and the yield has risen as fast as at any time in three years.

## What could be wrong
- I saw full-history tables before choosing the eight parts of the score. That flatters the score, and it still did not pass.
- Before 2020 the breadth counts only stocks that still exist. The book returns are round 19's own chains, with their own hindsight.
- The Sharpe figures are not net of cash unless they say so.

## Live sources
Breadth and flow: exchange daily summary (already fetched). Yields: ADB CSV, one to two days late. Rupiah: ECB. ETFs, VIX, commodity shares: Yahoo.

## Run
`fetch.py`, `fetch_adb.py`, `fetch_asia.sh`, `fetch_y2.py`, `build.py`, `signals.py`, then any test through `./r.sh <script>` (log in `data/`). Grids take a tag, a cost multiple and a delay: `./r.sh gate1.py 10`,
`sprint.py sp1 1 0`, `veto.py ve1 1 0`, `slot.py sl1 1 0`, `trail.py tr1 1 0`, `broad.py bd1 1 0`. `final.py` holds the cut-data check (score identical at three dates) and writes `trials.csv`.
