# Lab "attention", round 20

**Verdict: one book, "Watched Winners", tier WIN with a warning.** Buy winners and breakouts that more people are looking up on Wikipedia, in three markets at once (IDX, coins, US stocks).
Rolling proof April 2019 to December 2026, 1x, after costs: **17.8% a year, Sharpe 1.27, worst fall 15.4%**. At double cost 15.2%. Without its best year (2024) 12.8%.
The attention step adds about 4 points a year to the same books without it. Attention alone is not a strategy in any market.

## What the data says
| Question | Answer |
|---|---|
| Does attention jump before price? | Only a little. US large caps 2-3% a year, coins gross Sharpe 1.1 but 0.4 after costs and negative in 2026. Dead alone. |
| Does peak attention mark the end? | No. Selling winners at peak attention made the exit worse in 24 of 32 IDX books and 9 of 9 coin books. |
| What does it do? | It sorts price moves. A rise that people look up goes on; a rise nobody looks up stalls. US winners: growing readers +4% a year over the list, shrinking readers -2 to -6%. |
| As a short filter? | The other way round from the idea: losers nobody reads fall most. Shorting them, or shorting unread winners against read ones, earns 2.7% a year after costs (Sharpe 0.28). Dead. |

## The rule
Views: Wikipedia page views per article, hours up to 19:59 UTC, out by 23:40 UTC. Three measures, each ranked across the day's list: `a3` = last 3 days against the same weekdays of the past 8 weeks, `a28` = 28 days
against the 84 before, `yoy28` = 28 days against a year ago (all as logs), and `mix` = their average.
- **IDX** (`idx3.py`, 640 versions): close at a 250-day high, a 50-day high, or a daily gain above 2.5 standard deviations; attention rank above 0.6 or 0.8; 5 or 10 equal slots; buy next open; leave after 5, 10 or 21 sessions
  or at the first close under the 20 or 50-day average; with or without "more than half of all stocks above their average". Traded value above Rp 2bn a day, 100-share lots, a tick a side, no fills on limit locks.
- **Coins** (`coin6.py`, 288 versions): Binance perps with an article, 20 or 50-day high or a 2.5 deviation day, attention rank above 0.5 or 0.7, hold 3, 7 or 14 days, at most 10% or 20% a coin, with or without BTC above its 100-day average.
- **US** (`us_book.py`, 360 versions): stocks over $1bn, top 5, 10 or 20% by past return, of those the third or fifth with the fastest growing attention, held 5, 21 or 63 days in daily parts.
- **Each January** every market takes the five versions with the best Sharpe on all earlier days and splits its money between them.
- **Between markets**, monthly: money by the inverse of 126-day volatility. A market is traded only while the average of all its versions has earned money on all earlier days (`gate.py`). That keeps Korea out in every year.

## Rolling proof by year (%)
| Book | CAGR | Sharpe | Worst fall | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Watched Winners, three markets** | 17.8 | 1.27 | 15.4 | 4 | 13 | 22 | -12 | 19 | 58 | 35 | 10 |
| at double cost | 15.2 | 1.08 | 16.7 | 3 | 11 | 20 | -13 | 13 | 52 | 35 | 7 |
| coins and US a day late | 15.1 | 1.12 | 15.8 | 4 | 13 | 22 | -12 | 19 | 45 | 30 | 5 |
| same books, no attention | 13.4 | 0.94 | 15.8 | 6 | 3 | 19 | -8 | 16 | 36 | 32 | 4 |
| Korea forced in | 14.8 | 1.18 | 18.9 | -8 | 12 | 19 | -17 | 21 | 42 | 36 | 22 |
| buy and hold of the three markets, same weights rule | 10.4 | 0.76 | 36.3 | 8 | 20 | 26 | -20 | 17 | 25 | 25 | -10 |
| SPY | 14.8 | 0.81 | 33.7 | 16 | 18 | 29 | -18 | 26 | 25 | 18 | 8 |

2019 starts in April; coins join in 2022. Parts alone: IDX 8.3% (Sharpe 0.52; 13.1% and 0.76 from 2017), coins 29.0% (0.93), US 16.0% (0.84). The parts hardly move together (monthly correlation -0.31 to 0.26): that is where the smooth line comes from.
93 months, 58% up, worst -6.6%. First half (2019-22) 6.5% a year, second half 29.7%. Alpha over the three markets 14.5% a year (t 3.0).

## Luck checks
- **Another name's attention, whole procedure** (`joint.py`, 40 draws a market, 400 random joins): real Sharpe 1.35 against 0.92 +- 0.17, 20.7% a year against 11.6%; real wins 99.8%. With Korea in 97.8%. (Fewer versions than the book, so slightly other numbers.)
  By part: US wins 100%, IDX 95% (42 of 60 draws from 2019 with the final chain), coins 72%.
- **Leverage at 6% financing:** 1.5x 23.2% a year, fall 23%; 2x 28.3%, fall 33%, chance of a halving within three years 3%; 3x 37.3%, fall 49%, chance 26%. Sharpe falls from 1.27 to 0.98: leverage is size, not edge.

## What speaks against it
1. **Two fresh tests failed.** IDX 2008-13 with the old page counts: attention no better than another stock's attention (0.56 against 0.56). Korea 2016-26: breakouts reverse there with or without readers.
2. **News counts do not confirm it.** GDELT articles per US company (new download, 2015-26): same sign, 0.8% a year, beats luck in 3 of 4 draws only. Hacker News mentions: nothing.
3. 2024 and 2025 made most of the money, November 2024 alone 31% (coins). Without the best 6 of 93 months 6.7% a year is left. 2022 lost 12%: US and coin winners fell together.
4. The idea of joining the markets and the rule that keeps Korea out came after I had seen the parts. Each part's yearly choice is clean; the way of joining them was looked at in about 20 forms.
5. The coin part is the round 19 rotation book under another name (weekly correlation 0.73). If rotation stays on paper, count that slice once.
6. IDX prices before 2020 hold only stocks that still exist.

7. Fresh days are few: December 2026 to the 18th made 0.2%, without coins (their funding file ends 30 November).

## Sameness
`same.py`: "different" from all 69 round 19 files. Closest: leveraged engine B, daily 0.33, weekly 0.45. Coin part alone: SAME BET as rotation (0.73).

## Daily feed
Page views: `datasets.wikistat` on the public ClickHouse playground (hourly, 2-3.5 hours late, no account; scripts `fetch_wiki.py`, `ch.py`); the official Wikimedia dumps hold the same hourly files if the playground closes. Prices: the app's own IDX,
Binance and US feeds. Decide after 23:40 UTC for IDX (opens 02:00 UTC) and coins (00:00 UTC), before the US open for US stocks. The article lists need a refresh about twice a year.

## Files
`watch.py` (final numbers), `gate.py`, `joint.py`, `late.py`, `idx3.py` `idx8.py` `idx12.py`, `coin6.py`, `us_book.py`, `kr1.py`, `us_news.py`, `us_corner.py`, `us_ls.py`. Returns: `returns_watched_winners_3m.csv` (the book),
`returns_watched_winners_4m.csv` (Korea forced in), `returns_idx_watched_breakouts.csv` (IDX part). Every version tried: `trials.csv` (7,358 different versions, 9,827 lines with reruns; shuffled draws are not counted).
