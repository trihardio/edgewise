# Lab "onchain": chain data for timing and for picks (2026-12-23)

**Answer.** Classic chain figures (MVRV, active addresses, transactions, fees, hash rate, stablecoin supply, exchange inflow) add nothing to a plain
price trend. That holds for timing BTC and ETH, for picking coins or chains, and for warnings before falls. Two newer flow sources do carry something:
coins held at exchanges (a quiet long-short book, WIN by the brief's wording, but it rests on one exchange) and bitcoin ETF money (MOONSHOT).

12,509 rows are logged in `trials.csv` (a few tests were rerun after more data arrived, so some versions count twice). The first look at coins had only 27 of the 72 tradable ones.

## 1. Exchange drain (WIN, quiet)
**Idea.** Coins that people move onto exchanges get sold. Buy the coins whose exchange balance shrinks, short the ones piling up.
**Data.** DefiLlama's wallet lists, daily coin quantities since November 2022: Bitfinex, Bitget, Bybit, Crypto.com, Gate, HTX, KuCoin, OKX.
**Rule.**
- Net flow = daily change in coins held. A change over 25% of a balance in one day is a wallet added or moved and counts as zero. Balances under $300,000 are ignored.
- Score = minus the sum of net flow over 30, 60 or 90 days, divided by the average balance over the same days. Coin needs $500,000 on the exchange, $1M a day of Binance
  volume (30-day median), 55 days of prices and a Binance perp. A balance dated d trades at 00:00 UTC of d+1.
- Each day: long the best third, short the worst third, equal weights, half the account each side, held in overlapping sleeves of 7, 21 or 42 days.
- Sources: each exchange, all added up, or the average rank over exchanges: 90 versions. Each half year the 5 with the best Sharpe on earlier days are averaged.
- Costs: 0.05% plus 10 bps a side, real funding, daily rebalancing paid. Funding data ends 29 November 2026; December uses spot returns.

| 1x, after costs | 2024 | 2025 | 2026 | a year | Sharpe | worst fall |
|---|---|---|---|---|---|---|
| **Rolling, perps both sides** | +9 | +14 | +7 | **+10.1** | 1.08 | 9.4 |
| Same, spot longs | +17 | +8 | +2 | +9.0 | 1.03 | 9.0 |
| Same, costs x2 (perps) | | | | +6.3 | | |
| Treasury bills, about | 5.2 | 4.3 | 3.8 | 4.4 | | |

- Without the best year +8.1%. t 1.9 on 156 weeks. 0 of 40 runs with shuffled coin names did as well (95th percentile Sharpe 0.51).
- Scores cleaned of volatility and momentum: +11.9%. Balances refreshed once a week: +9.6%. Five days later: +8.5%. Only coins over $5M a day: +4.2%.
- After BTC, alts, low volatility, momentum and size, +7% a year is left, but only t 1.4.
- Closest round 19 book: Failed Bounce, 0.31 daily and 0.39 weekly. Different bet.

**What could break it**
- **It is mostly Bybit.** One rule (60 days, thirds, 21-day sleeves) by exchange, Sharpe since March 2023: Bybit 1.8, Bitget 0.9, HTX 0.0, Bitfinex -0.3, OKX -0.4.
  Then the three loaded after the rule was fixed: Gate 0.5, KuCoin 0.4, Crypto.com -0.9. Without Bybit the rolling chain loses 1.9% a year.
- With five exchanges the same chain showed +15.3% (before I charged for daily rebalancing). It fell to +10.1% with eight. I report the last one.
- No dated copy of the balances exists, so I could not measure later corrections. Signs that history was kept as it went: token lists grow in steps, and from mid 2024
  coins that died later are covered as often as living ones of the same size. In 2023 they were covered less.
- Q4 2026 is -5.4%, December -3.6%. Binance's own balances (the largest, a very large file) are not in: I stopped the download because at 12 KB a second it blocked the other labs.

**Live source:** `https://api.llama.fi/protocol/bybit` and the other slugs, free, no key, large (Gate was over 25 MB compressed). Once a week is enough. Save every copy, so corrections can be measured.

## 2. ETF money (MOONSHOT)
**Idea.** The day after money enters the US spot bitcoin funds, crypto drifts up; after outflows it drifts down. The number spreads during the night.
**Rule.** Five votes on the BTC fund flow of US day d: above zero, above its last 5-day average, above its 20-day average, above its 60-day median, above its 120-day median.
Average them (-1 to +1). Hold that share of BTC, ETH and SOL perps, a third each, long or short, from 08:00 UTC of d+1 until the next figure. Costs 0.07% a side, funding.

| 1x, after costs | 2024 | 2025 | 2026 | a year | Sharpe | worst fall |
|---|---|---|---|---|---|---|
| **Rolling, choosing 10 of 648 versions each half year** | | +3 | +16 | **+9.5** | 0.43 | 23 |
| Average of all 648 versions, nothing chosen | +14 | +13 | +42 | +24.5 | 0.97 | 23 |
| The rule above (written after seeing the data) | +41 | +32 | +88 | +57.5 | 1.16 | 42 |

- Rolling at double costs: -1.7%. Average of all at double costs: +11.5%. Luck check, flows moved in time: 10% did as well as the rolling chain, 0 of 100 as well as the average.
- 20 of 20 large coins point the same way (ETH +61 bp between inflow and outflow days, t 2.4). Three publishers agree. The price move of the ETF day does not explain it.
- The drift is over after one day: entering at 16:00 UTC keeps a third of it, at 20:00 it loses.
- **Against it:** the futures fund BITO, with daily share counts since 2021, points the other way (inflows were followed by falls). ETH fund flows say nothing.
  So the evidence is 740 flow days in one three-year stretch, and 10 good days make most of the rolling profit.
- Closest round 19 book: Rotation plus Core, 0.33 daily and 0.45 weekly.

**Live source:** `https://etfs.llama.fi/flows`, free, no key, 10 KB. It had 22 December at 03:54 UTC on the 23rd (-$85.6M) and the corrected figure (-$77.3M) by 05:17. Read it at 07:45 UTC.

## Dead, with the number
- **BTC timing with 2,528 chain gates:** rolling Sharpe 1.36 against 1.37 for price gates and 1.31 for plain trend. ETH 0.84 to 0.95 against 0.97.
- **Stablecoin supply growing, on top of trend:** BTC 40% a year against 44.5%, round 19 rotation 57% against 67%.
- **Dollars arriving at exchanges as a BTC dial:** the 30-day version made 47% a year, 60 days made 12%, the rolling choice 16% against 20.5% for trend.
- **Warnings before 10% and 15% falls:** best of 115 alarms was right 40% of the time, luck gives 36%. Selling on them cut trend from 44% a year to 17% or less.
- **Coins with the busiest chains (72 coins, 96 versions):** median Sharpe -0.20. The 0.84 of the first look came from having only 27 coins loaded.
- **Rising active addresses as a filter on coin trends:** Sharpe 0.85 against 0.36 for falling ones, but no better than trend alone, and -4% to -8% a year since 2022.
- **Model on 72 coins:** price only +5.6% a year, chain figures only -2.1%, both +3.3%.
- **Which chain to own (stablecoins, DEX volume, value locked, 152 versions):** rolling -7.5% a year since 2022, all chains with BTC trend +1.4%.
- **88 exploits:** no drift after the first day (t below 1). **Crypto stocks, 112 looks:** nothing above t 1.8 beyond their BTC beta.
- **Fading BITO flows:** +15% a year, nearly all in 2022, -2% at double costs.
- Not tested: Hyperliquid positioning (no free history), bridges, mempool.

## Data notes
- Coin Metrics never revised MVRV, addresses, transactions, fees or hash rate between 2021 and 2025. It did revise exchange flows: half the days by 5% to 35%, some by 700%.
- bitcoin-data.com and bitbo.io show ETF flows two or more trading days late.

## Files
`drainlib.py`, `cexlib.py`, `s27_drain_final.py`, `s28_attrib.py` (drain); `flowlib.py`, `etfgrid.py`, `s23_etf_wide.py`, `s29_etf_all.py`, `s18_etf_book.py` (ETF); `s30_close.py` (closing numbers and
today's picks); `fetch_cex.py`, `fetch_cm.py`, `fetch_cm2.py`, `fetch_llama.py` (data). Returns: `returns_exchange_drain.csv`, `returns_etf_flow_follow.csv`, `returns_etf_flow_average.csv`.
