# Review of lab paper_gap, round 22 (24 December 2026)

Both rules were rebuilt from their text and the raw bars before the lab's code for them was opened. Both hold. The folder of the earlier attempts did not exist,
so nothing here is inherited.

| Claim | Lab: a year, Sharpe, worst fall | My rebuild | Verdict |
|---|---|---|---|
| Venue Fade, average of 128 versions, sold at 00:01 | 17.2%, 1.57, 9.4% | 16.9%, 1.54, 9.4% | HOLDS |
| Crash Net, average of 384 versions | 27.4%, 2.64, 5.2% | 28.8%, 2.65, 4.9% | HOLDS, but it has paid about 6.5% a year since January 2025 |

| By year | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 to November | 1-24 December |
|---|---|---|---|---|---|---|---|
| Venue Fade, mine | | 4.7 | 2.8 | 3.0 | 41.5 | 37.4 | +1.18% (lab +1.25%) |
| Crash Net, mine | 97.7 | 5.3 | 26.0 | 50.7 | 8.4 | 4.0 | +0.48% (to the 23rd) |

## Venue Fade
- **Same result as the lab.** At the 00:00 price I get 17.7% and a daily correlation of 0.999 with its file. I fetched the minute bars myself: 371 of 375 entries. The other four use the 00:00 price.
- **The listing dates are right.** I asked Upbit, Bithumb and Coinbase again for all 344 coins in the list: every first day is the same. The seven coins Upbit later delisted use the
  notice date plus two days, so their entries are approximate. Without them: 16.3%.
- **It is not luck.** Other liquid coins on the same days: median -2.3% a year, best of 1,000 draws +6.3%. The same coins on other days: median -4.5%, best +4.9%. No draw came near.
- **It is not the market.** Beta to bitcoin 0.01, to all coins -0.04.
- **Speed matters a little.** Sold at 00:05 it makes 16.6%, at 00:15 15.9%, at 01:00 14.7%.
- **Costs.** Twice the costs at the 00:01 fill gives 15.0%. The lab's 16.6% was measured on the 00:00 fill. At 1% a side on the coin 11.3%, and 2023 and 2024 lose.
- **Few trades carry it.** Without the best 5 events 12.7%, without the best 20 7.2%. The best one, BANK in July 2026, made 6.4 points of 71.
- **Two good years.** 2022 to 2024 paid 3% to 5% a year, too little to tell from zero (t 1.0 by month). Without 2025 it makes 11.3%.
- **The gain over the January pick is likely, not proven.** With my own picks t is 1.9 (lab 2.3), and the average loses by about 2 points in both 2023 and 2024. The average has a higher Sharpe
  than 92% of versions drawn blind each year.

## Crash Net
- **The lab's file is not a new simulation.** It is, to eight decimals, the mean of the 384 versions the round 20 reviewer stored. This review is a second, separate build from the 15-minute bars: daily
  correlation 0.989. Most of the 1.4 points between us is one day, 19 May 2021 (3.2 points).
- **A slip in the rule text.** The lab's numbers include a few coins that trade only on Bybit (0.1% to 0.5% of coin days). My build is Binance only, as written, and loses nothing by it.
- **The average beats the January pick** by t 4.9 at equal risk, in every year (lab 3.4). All 384 versions made money.
- **Costs.** Twice the costs 26.4%. Market sales 1% worse 15.8%, and then 2022 and 2026 lose.
- **It depends on the fill.** If the price must trade 1% through the order: 19.1%. 2% through: 13.1%. In both cases 2026 loses. About a third of the profit exists by the end of the
  quarter hour that filled the order. No history shows whether Binance took the orders in those minutes.
- **The fall inside the bar is real.** On 10 October 2025 the account stood 53% down at 21:15 with 98% of it invested, and ended the day 3.4% down. On 19 May 2021 it stood 34% down. At 2x the
  first of these is a wiped-out account. The 4.9% worst fall is a midnight figure: do not size by it.
- **The edge is fading.** 2025-26: 6.5% a year, Sharpe 1.0, t 1.4 by month. The last twelve months: 5.0%. Without 2021: 18.0% a year. Without the best 20 days: 11.9%.
- **It is a bet on market-wide crashes.** The 257 days on which ten or more coins filled made all of the profit; the other days lost 2.5 points.
- **December.** The average made +0.48%, the live version +1.49%, over one crash day (4 December). Too little to choose between them.

## For paper
Replace the two running accounts, do not add to them: each is the same bet as before. Expect Crash Net to earn nearer 5% to 7% a year than 27% until the market crashes again, and keep it at 1x.

## Not checked
Order-book depth at the minute of entry or in the crash bars; exchange outages; Bithumb's delisted coins; the lab's paper-against-backtest table (faults 3 to 11 of its report), which is outside these two claims.

## Run, from the project folder through `scripts/heavy.py`
Venue Fade: `vf_build.py`, `vf_min.py`, `vf_sim.py`, `vf_attack.py`, `vf_dates.py`, `vf_luck.py`, `vf_dec.py`. Crash Net: `cn_build.py` (also with `.01` and `.02`), `cn_sim.py`, `cn_attack.py`, `cn_gap.py`,
`cn_dec.py fetch`, `CN_DEC=1 cn_build.py`, `cn_dec.py run`. Both: `vs_pick.py`, `stats.py`. Outputs are in `data/*.txt`; my daily returns are `returns_venue_fade_all128_own.csv` and `returns_crash_net_all384_own.csv`.
