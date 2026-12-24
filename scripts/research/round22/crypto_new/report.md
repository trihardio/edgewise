# crypto_new: coin data nobody here had used (24 December 2026)

**One survivor, tier WIN: the Gate Crowd Book. Strict rolling test, 1x, after costs, January 2024 to 22 December 2026: +32.1% a year, Sharpe 1.78, worst fall 11.8%.**
It reads the crowd on Gate.io (who was forcibly closed, how much money stands behind each account, how one-sided the accounts are) and trades Binance perps against it, half long, half short.
It is not a sure thing. Its history starts in October 2023, ten coins make most of the gain, and one part of it failed on older data. Start it small on paper.

## What to trade
Facts per coin, from Gate's public contract statistics, known at 00:00 UTC, traded then on Binance USDT perps:
1. **Forced side:** (long liquidations minus short liquidations) / mean open interest over 7, 14 and 30 days. Buy where shorts were forced out, short where longs were.
2. **Money per head:** open interest / (long accounts + short accounts), 5-day mean of the log. Buy high, short low.
3. **Fade the crowd:** long accounts / short accounts, 5-day mean of the log. Buy low, short high.

Coins: the 100 most traded Binance USDT perps (30-day median volume of at least $2m, listed 60 days or more, dead ones in). Turn each fact into ranks, add them, buy the top fifth, short the bottom fifth,
equal size, 1/14 of the book new each day, each part held 14 days.

## Three ways to count it, from strict to kind (after costs, 1x)
| | a year | Sharpe | fall | 2024 | 2025 | 2026 | 2x costs |
|---|---|---|---|---|---|---|---|
| **Strict: the facts too are chosen each January from the past, best 10 of 118 (the claim)** | **32.1%** | **1.78** | **11.8%** | -9.0 | +57.0 | +60.6 | 22.8%, 1.33 |
| The strict choice, traded on fresh coins (volume ranks 101 to 200) | 20.9% | 1.47 | 10.2% | -2.9 | +14.7 | +58.1 | 13.4%, 0.99 |
| Three facts fixed, versions chosen each January from 168 (facts picked with hindsight) | 44.9% | 2.12 | 11.4% | +26.4 | +39.6 | +71.1 | 36.0%, 1.77 |
| Three facts fixed, fresh coins (ranks 101 to 200) | 41.0% | 1.78 | 11.2% | +13.8 | +36.0 | +80.0 | 28.7%, 1.33 |

- Strict: 52% of days green, 54% of weeks, 58% of months, worst day -4.8%, worst month -4.1%, t of the mean 3.1. The first four quarters made nothing: in January 2024 there were two months to learn from.
- Per trade (one coin, one daily part, 14 days): 50.9% won, +0.68% each, winners +19.0%, losers -18.3%. The three-fact book: 53.0% won, +2.23% each.
- Without the best year: Sharpe 1.43. A day late: 31.2%, 1.74. The number was 26.5%, 1.52 when the ten books were run side by side and not netted.
- **Without its 10 best coins: 7.0%, Sharpe 0.54 (three-fact book: 23.1%, 1.34).** In the three-fact book they are mostly longs that ran: LAB, PIPPIN, SIREN and BTW gave 10 to 13 points each. A few big winners pay for everything.

## Luck checks
- Ten facts drawn at random each January: median Sharpe -0.45, best of 25 1.54. The book 1.78.
- Same weights given to other coins, before costs: 95% at 1.06, best of 60 1.58. The book 2.23.
- Bitcoin at the same swings: 1.5% a year. Beta to bitcoin -0.06.

## Where it holds and where it breaks
- **Holds** in separate bands of coins (four-fact version): ranks 1-25, 26-50, 51-100, 101-150, 151-200 all make a net Sharpe of 1.0 to 2.0, and the bands move alone (correlation 0.2 to 0.4).
- **Breaks below about $5m of daily volume:** ranks 201-300 make a net Sharpe of -0.04. Gate perps outside Binance's top 100 on that day (dead ones in) make 0.28, those not on Binance -0.40. Do not widen it.
- **The forced side is not proven before October 2023.** Real forced positions on Bitfinex lost in 2022 (39 coins, Sharpe -0.4 to -1.2). On first-of-month files Binance agrees (t 3.2 over 2020-26), OKX and Bybit hardly.
- **Open interest for the volume was taken out.** It worked from 2023, but lost on Gate's recorded numbers from August 2020 to October 2023 (Sharpe -0.89, t -1.9). The strict chain still picks it, because it knows nothing of that test.
- Gate's archive was not rewritten: open interest recorded at the time ranks coins the same way (0.99 in every month).

## Same bet?
No. Strict book: 0.44 weekly with Big Money Lean on OKX coins, 0.41 with the Flow books. The three-fact book is closer: 0.59 weekly with Flow v2; over six older coin books together it adds a yearly Sharpe of 0.68 (t 1.4), so in the
whole mix it is a small help. Best partner: Winner Picker (-0.16; half and half 3.39, from 2.20 and 2.21).

## A second use (a lead, not a claim)
Making positions of the live books up to 50% bigger or smaller by the score (four facts, so open interest for the volume still in; the facts were picked in the same years), at equal risk since November 2023: Miner All +6.7 points a year (t 2.6), Big Money Lean +7.2 (t 1.8),
Winner Picker +4.8 (t 1.9), Flow v2 +4.0 (t 0.8). Scores handed to other coins do not do this. `veto.py`.

## Live source and wiring traps
`api.gateio.ws/api/v4/futures/usdt/contract_stats`: free, no key, one request a coin.
- **The daily row's liquidations are filled in one to two days late.** Add up the hourly rows (complete within minutes, about 2,000 hours kept).
- The archive counts open interest double until 31 December 2024. About 8% of coins (ICP, FIL) stand 4.5 times too high. Rank coins within one day only.

## Dropped (number that ended it)
Book depth ("fade the wall", 2023-26): yearly choice 5.3%, Sharpe 0.40, below zero at 2x costs. Supply growth 2020-26: 3.8%, 0.35. Hyperliquid share and trade size: 15.2%, 1.09, 0.66 at 2x costs, nothing added to the mix.
Coinbase price gap by coin: gone since 2024. Kraken's liquidations: -1.6 to 0.2. Listings and drops on 37 exchanges, 174 versions: best 0.68, on the top 100 never above 0.2. Selling options on SOL, XRP, AVAX, BNB: 0.3% a week and shrinking. Grayscale trusts: thin.
Buying after a market-wide flush: 48 events, Sharpe 1.0, but -0.6 in 2026. Gate's stock perps: months of history only. New Hyperliquid listings: -2.9% on day two, 11 events since 2025.
Airdrop and points calendars: no free source with an honest history found.

## Files
`strict_final.py` (the claim, `returns_gate_crowd_strict.csv`), `final3.py` (three facts, `returns_gate_crowd3.csv`), `held3.py` (held as sold), `bands.py`, `gx2.py`, `n1.py`, `b1.py` (fresh data), `veto.py`. Shared: `base.py`, `g2.py`, `g3.py`, `g5.py`.
Older returns files here (`returns_gate_crowd.csv`, `returns_forced_side_rolling.csv`, `returns_crowd_map.csv`, `returns_hyperliquid_share.csv`) are earlier steps, not claims. About 6,370 versions are in `trials.csv`.
