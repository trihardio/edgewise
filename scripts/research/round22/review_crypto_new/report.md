# Review of crypto_new: Gate Crowd Book (25 December 2026)

**HOLDS. Rebuilt from raw data with my own code: 34.7% a year, Sharpe 1.80, worst fall 11.8% (lab: 32.1%, 1.78, 11.8%). 2024 -9.0, 2025 +56.0, 2026 to 22 December +71.0.
2x costs: 24.7%, 1.36. Plan on 10 to 18, not on 35.** Two of three years earn, and a few coins make most of it.

## How it was rebuilt
- My own daily bars from Binance hourly files, funding by its real payment time, Gate's rows as downloaded, my own engine. Before I opened the lab's code I also wrote my own list of 118 facts: 26.9%, Sharpe 1.58 (2x costs 23.7%, that one without the cost of daily resizing). The idea does not hang on the lab's exact list.
- The lab's weights reproduce its returns file exactly, and its prices, funding and costs equal mine.
- With the lab's exact picks my engine gives 32.1%, 1.75. My own January choice differs in one fact (tenth place in 2026: Sharpe 1.52 against 1.48), and that alone moves 2026 from about 62 to 71. That is how noisy the number is. Another rounding of "a fifth" gives 36.4%, 1.84.
- My first panel lacked 23 coins and gave 28%. Three single-coin days caused most of that: 龙虾 +207% on 1 October 2026 and +117% on 12 September 2026, Q +248% on 26 October 2026, H +155% on 24 October 2025. All are real in Binance's own archive.

## What I tried to break
| Test | % a year | Sharpe | Fall |
|---|---|---|---|
| Held as sold (coin counts fixed 14 days) | 33.5 | 1.53 | 11.9 |
| A day late | 35.4 | 1.80 | 11.6 |
| Without funding | 25.2 | 1.35 | 15.9 |
| Ranks 1-50 / 1-75 / 1-150 / 1-200 / 11-110 instead of 1-100 | 23.4 / 18.4 / 21.1 / 24.7 / 25.6 | 1.02 / 1.12 / 1.58 / 1.97 / 1.64 | 30 / 18 / 15 / 9 / 9 |
| Held 5, 7, 21, 28 days | 32.8 / 34.4 / 31.2 / 26.6 | 1.75 to 1.93 | 9 to 17 |
| Best 3, 5, 15, 20, 30 facts | 25.6 to 35.1 | 1.39 to 2.10 | 11 to 16 |
| Fresh coins, ranks 101-200 | 22.7 (2x costs 14.8) | 1.54 (1.06) | 10.7 |
| Without its 10 best coins | 7.7 | 0.57 | 13.9 |
| Without its 10 best and 10 worst coins | 17.2 | 1.17 | 12.4 |
| Every daily coin move cut at 50% | 19.5 | 1.23 | 12.5 |

(These rows use my own rounding, base 36.4%, 1.84.)
- **Top 100 is the luckiest coin count** of the six I tried; the others average about 23% a year.
- **Funding is a large part of 2026:** 23.5 of that year's points (LAB, RIVER, PIPPIN, BTW). SIREN and RIVER match Binance's archive; LAB does too once the payment at the month's edge is counted.
- **Partly momentum:** correlation 0.52 with 30-day momentum on the same coins. Over momentum, size, funding, calm and the market it keeps 10.5% a year, weekly t 1.3: not proven to be separate.
- Over four older coin books together (Flow v2, Big Money Lean, Miner All, coin picker): +14.8% a year, t 1.2. Highest weekly correlation 0.47 (Lean on Gate and OKX).
- Same weights on other coins, before costs: 95% at 1.02, best of 100 2.12, book 2.27. Block bootstrap: 5% to 95% is 17 to 64% a year; it knows only these three years.
- Trades: 50.8% won, +0.79% average, winners +19.4%, losers -18.4%. Agrees with the lab.

## The three-fact form (what the lab wants on paper)
30 of 168 versions each January: 47.5%, 2.24 (lab 44.9%, 2.12; correlation 0.995). Fixed at gross 1: 86% a year, 2.64. **Neither is a proof:** the three facts were picked after seeing the same years. It is closer to Flow Book v2
(0.60 weekly) and adds 13.3% a year over the four older books, t 1.2.

## Data
- Checked live: Gate's daily row carries the open interest and accounts of 23:00 UTC on its own date, so the signal is honest at the next 00:00.
- **New trap, not in the lab's notes: Gate's daily liquidation rows stay almost empty on about 1 day in 16, for good** (24 days in 2024, 21 in 2025, 24 in 2026; 18, 19, 25 and 26 November, 3 and 9 December 2026 among them). The hourly rows have them.
  Leaving those days out changes 36.4% to 35.0%. The live book must add up hourly rows, and will then differ a little from the test.
- Gate has data for 97 to 99% of the top 100 on each day; dead coins are in.

## Not checked
Whether Gate itself changed old liquidation figures before the lab first saved them. The lab's Bitfinex, Tardis and Gate-only tests, and `veto.py` (a lead, not a claim). Real order-book fills.

About 40 versions tried here. Code: `build.py`, `join.py`, `eng.py`, `mypool.py`, `exact.py`, `round.py` (the headline), `robust.py`, `expo.py`, `last.py`, `gate_live.py`.
Returns: `returns_gate_crowd_strict_rebuilt_lab_rounding.csv`, `returns_three_facts_rebuilt.csv`.
