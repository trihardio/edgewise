# Wildcard lab, round 20 (2026-12-23)

Seventeen ideas nobody here had tried, 5374 versions counted in `trials.csv`. Fourteen are dead. Three are left, all of one family: **a coin that people buy for a dated event falls once the event starts.**

| Book | Tier | Rolling return a year, 1x, after costs | Sharpe | Worst fall | Days behind it |
|---|---|---|---|---|---|
| Kick-off short | WIN, but only for a small account | 34.4% on $5,000 (12.0% on $100,000) | 2.91 | 1.8% | 174 |
| Upgrade fade | WIN, modest | 18.0% | 0.94 | 22.0% | 481 |
| Prize fade | MOONSHOT, weak in 2026 | 36.1%, but -4.6% without 2025 | 1.17 | 33.4% | 523 |

| Year | 2022 | 2023 | 2024 | 2025 | 2026 (to 21 Dec) |
|---|---|---|---|---|---|
| Kick-off short, $5,000 | | | 43.4 (from 19 Jan) | 34.2 | 23.4 |
| Upgrade fade | 15.6 | 32.7 | 29.3 | -1.2 | 16.0 |
| Prize fade | | -9.4 | 12.2 | 292.4 | -14.6 |

None moves with a round 19 book: highest daily correlation 0.16 for the first two, 0.20 (listing short) for the third. They do not move with each other or with Bitcoin either (0.08 at most).

## 1. Kick-off short (`fan6.py`)
Football clubs have tokens on Binance. Holders buy before a match; the token falls from kick-off, win or lose.
- **Proof of the effect:** 2,956 official matches since 2021, -0.76% against Bitcoin in 3 hours (t -10). Never-used names on Gate: 1,222 matches, -0.95% in 6 hours (t -5.8). 114 Formula 1 starts for the ALPINE token, -0.65% (t -4.2).
  Shares of 15 listed clubs since 2003: 13,669 matches, -0.49% to the next close (t -11).
- **Rule:** each January a ridge regression (15 facts: competition, run-up over 24 and 72 hours, volume, home or away, recent falls) learns the fall after 6 and 24 hours from all earlier matches. Trade when the expected fall beats spread, fees and borrow by the chosen margin.
  Sell in the last 10 minutes before kick-off, buy back after 6 or 24 hours. Size: 1/4 of equity, or in the proportional settings 1/8 per 1% of expected net fall (0.075 to 0.5). A day's trades together at most 1x, 0.5x for 24 hour holds.
- **Fills are real:** average price of other people's market sells before kick-off and market buys at the exit, from Binance trade prints. Fees 0.1% a side, borrow 0.35% a day.
- **Checks:** same trades on random matches total 14.7% (95th percentile 28.7%), real 143.4%. Fees and borrow doubled: 29.8% a year. 1% extra slippage a trade: 19.1%. Without Paris: 21.2%. Without the best 10 days half of the profit is left. 242 matches, +2.1% a trade, 65% win.
- **What could break it:** the size. Binance lends one account 5,000 PSG, CITY, JUV or ACM and 1,000 ATM or ASR, about $700 to $1,200 a trade today: near $1,500 a year on $5,000. Whether coins are there to borrow on a match night cannot be seen in history. Profit shrinks each year.
- **Live, free:** ESPN schedule, Binance spot bars, trades and margin limits (all used here without a key).

## 2. Upgrade fade (`fades.py`, `up3.py`)
Exchanges announce the hour of a coin's network upgrade or hard fork about 1.5 days ahead. The coin is bought into it and sold after.
- **Rule:** at the first full hour after the upgrade, short the coin's perp, long BTC and ETH half each; skip coins up 10% or more in 72 hours against the average coin. Close after 96 or 168 hours. 1/4 of equity a trade, all together at most 1x.
  The five best past settings of 150 are held in equal parts, chosen each January. For 2027: 168 h and 96 h with BTC and ETH, equal and volatility size, and 96 h with a 15-alt hedge.
- **Events:** 610 on 481 days, 2020 to December 2026: 384 from Binance, 226 from Bybit only. +1.0% a trade net at 96 hours (t 2.4), +1.55% at 168 (t 2.1), 62% and 66% win.
- **Checks:** the same coins at other hours: total -4.7%, 95th percentile 59%, best of 40 draws below the real 127%. All 150 settings held together: 10.1% a year, Sharpe 0.83. One hour late 11.2%, six hours late 11.1%. Without 2023 14.5%.
  Costs doubled 3.8%, about Treasury bills. Bitcoin at the same volatility 3.2%. At 2x: 33.7% a year, worst fall 41%, 18% chance of a 50% fall within three years.
- **Weak spot:** the independent source agrees only in part. Coins that only Bybit announced (228, 2024-26) fell 0.65% to the average coin in 96 hours (t -1.2) against 1.74% on Binance's list, and paid only at 168 hours (+1.74% net, t 2.2). 2025 made nothing. My guess for the future is 5 to 10% a year, not 18%.
- **Live, free:** Binance notice list and texts, Bybit announcement API and pages, public perp bars and funding.

## 3. Prize fade (`campfade.py`, `fades.py`)
Exchanges pay prizes for trading a young coin. The coin falls when the prize starts (Bybit) and when it ends (both).
- **Rule:** short coins under 180 days old at the first hour after a prize starts or ends, BTC and ETH long against it, 96 or 168 hours, 0.15 of equity a trade, at most 1x together, yearly choice among 162 settings.
- **Numbers:** 824 young-coin trades on 523 days, +2.7% net at 96 hours (t 3.4), 64% win. Coins of the same age at other times: total -28%, 95th percentile 30%, real 241%. Costs doubled 24.9% a year.
- **Why only a moonshot:** 2025 made all of it. 2023 and 2026 lost. In 2026 the average trade was near zero and Bybit ran far fewer prizes. Watch it on a small paper account; do not fund it.

## Dead, with the number
Pendle fixed yield (rolling 2.5 to 4.0% a year), S&P index changes (t under 1.7), new ETFs (1.3% a year after beta), Boros (0), IDX monitoring board and letters (t 1.0 for buyers), exchange notices of 23 kinds (rolling -10.6% a year),
collateral-ratio cuts (no fall), OKX borrow cost (funding eats it), BNB around free-token programs (+1.0%, t 2.2), copying US Congress (alpha 2.0% a year, t 0.9), Treasury auctions (5.7% a year over cash since 2010, -2.9% since 2022),
shorting club shares (BVB, Juventus, Lazio, Man United lose after 2020), the night price of USDT in rupiah (foretells the Jakarta open gap, rank correlation -0.21, and nothing after it). IDX rights: no price data.

## Run it
`*_dl.sh`, `cong_dl.py` fetch; `fan6.py`; `altidx.py`, then `run_final.sh`; `picks_2027.py`; `next_events.py` lists what comes next from the notices on disk. Returns: `returns_kickoff_short.csv`, `returns_upgrade_fade.csv`, `returns_prize_fade.csv`.
