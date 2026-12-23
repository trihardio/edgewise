# Review of the lab crypto_regime (round 20, 2026-12-23)

**Verdict on "As-One Seller": WEAKER, but real.** I rebuilt it from raw Deribit prints and raw Binance bars with my own code before opening the lab's.
With the January choice made inside my own build it makes **6.8% a year, Sharpe 1.11, worst fall 9.8%** (lab: 7.0%, 1.47, 4.1%).
The return holds. The small worst fall does not: it depends on which of 32 near-equal versions January picks. I found no future data. The WIN tier can stand; **size it for a 10% fall at 1x, not 4%.**

| After costs, 1x | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | A year | Sharpe | Worst fall |
|---|---|---|---|---|---|---|---|---|---|
| Lab's file | 8 | 11 | 1 | 7 | 15 | 0 | 7.0 | 1.47 | 4.1 |
| Lab's picks, my build | 6.6 | 9.0 | 1.1 | 7.1 | 13.6 | 0.0 | 6.2 | 1.60 | 3.1 |
| Lab's picks, my trades, the lab's state file | 8 | 12 | 1 | 7 | 15 | 0 | 7.2 | 1.56 | 3.7 |
| **My build, my own January choice (corrected file)** | 9.8 | 12.9 | 0.9 | 7.2 | 9.2 | 1.3 | **6.8** | **1.11** | **9.8** |
| The same, 2x costs | | | | | | | 5.5 | 0.89 | 10.8 |
| Average of all 32 versions, no choice | 14.4 | 11.0 | 1.5 | 8.9 | 12.3 | 1.0 | 8.1 | 1.83 | 5.0 |

Without its best year (2022) the corrected file makes 5.6% a year, 4.8% at 2x costs. Returns: `returns_as_one_seller_corrected.csv`.

## Why it is weaker
- **The January choice is a coin toss.** The lab's build picks "0.6, all three, every weekday" each year. Mine picks 0.5 or a soft key, mostly Fridays only. Over 12 builds (3 versions of the state, 4 ways to fill),
  the chain made 3.8% to 11.5% a year (middle 6.7%), Sharpe 0.72 to 1.58 (middle 1.13), worst fall 3.6% to 10.8% (middle 8.8%). The lab reported one of the calm ones.
- **Friday-only versions put a whole week's sale on one day.** That is where the 9.8% fall comes from (28 June to 26 July 2022). Selling a seventh each day is calmer by design.
- **The 3x line is too kind.** Lab: 21.5% a year with a 12.2% fall. My chain at 3x: 20.5% with a 28.1% fall.
- **DVOL did not exist before 24 March 2021.** The rule does not say so. Until then the lab uses a stand-in from traded options, which could be known at the time. With true DVOL only, 2021 drops from
  +6.6% to +0.8% on the lab's picks, and the whole run to 5.1% a year.

## Gaps between the two builds
- **Option prices agree.** With the lab's state file my trades match its daily returns at 0.98 and its weekly returns at 0.99.
- **State.** Mine first gave 4.6% a year: I had read `corr90` as a 90-day variance ratio. It is the 90-day mean of the squared average z. With that fixed, mine matches the lab's at 0.98.
  The rest is one detail: I keep the coins of day t for the whole window, the lab uses each day's own list (0.997 when I do the same). That moves the return from 6.1% to 6.9%.
- **Weekday entries priced on 05:00 to 11:00 trades, before the 12:00 order.** Harmless. Prices from trades after 12:00 give 6.2% against 6.1%.

## Attempts to break it that failed
- **Real fills.** Sells at the hour's low and buys at its high, exact strikes, after 12:00: lab's picks 5.5% a year, Sharpe 0.98, fall 7.1%. Another half of the spread on top: 5.3%.
- **Luck.** The state slid in time 378 times: best 5% reach Sharpe 1.02, highest 1.48, the real one 1.85 (0.6, all three, every weekday, all years). Both keys slid together: middle -0.11.
- **Small choices inside the state.** 22 variants (40 to 200 coins, windows, ranks, without bitcoin and ether): 5.2% to 7.6% a year, Sharpe 1.04 to 1.76. All positive.
- **Threshold** 0.4 to 0.8 on both keys: all positive, 8.9% falling to 1.5%, because fewer days qualify. All 32 versions made money from 2021 on (3% to 18% a year).
- **Fresh years** (Friday, soft keys): 2019 H2 +9.4%, 2020 +10.7%, Sharpe 1.53. Lab: +6, +7, 1.50.
- **Market exposure:** beta to bitcoin 0.01. BTC alone Sharpe 1.69, ETH alone 1.60.
- **Few trades:** 25 episodes, 21 won. The best three make 41% of the profit. t is 4.2 on episodes. Resampled in 60-day blocks, 5% of histories earn under 3.5% a year.
- **Trade table:** 34 Fridays, 87% won, 0.23 R on average (lab: 40 Fridays, 84%, 0.22).
- **Data:** five coin-months fetched again from Binance, dead coins included, match the archive exactly on closes and volume on every day it holds. It lacks the last days of FTT (14 to 30 November 2022, 16 of the 17 without trading) and of LUNA (12 and 13 May 2022, the first a 99% fall), one coin of 80 each time; capping returns at 30% changes nothing. Today's half-spreads on the 9-day expiry are 2.5 bp on the wings and 4 to 6 bp nearer the money, what I charge.

## What key 2 really does
DVOL alone earns more (8.3% a year) but falls 16.4%. "Coins move as one" does not raise the return: it cuts the fall. It was found by looking at 2021-26 results.

## Sameness
0.13 daily and 0.09 weekly with the round 19 options book, 0.30 in weeks when the seller is open. Adding it at 1x lifts that book's Sharpe from 0.94 to 1.19.

## For the paper account
Trade the plain rule (0.6, all three, every weekday) and drop the January choice. Expect about 6% to 7% a year on top of interest, idle years like 2023 and 2026, and a fall of up to 10% at 1x.

## Not checked
Margin and coin collateral, tax, the SOL result, the nine-book weights, the smallest order sizes, and quotes on other days. The early-year spread markup (1.1x to 2x) is an assumption. A capped weekly loss of about 8% to 9% at 1x
has never happened in the data, so no figure here includes one.

## Run
`state.py`, `ext.py`, `trades.py BTC`, `trades.py ETH`, `book.py`, `gap.py` (lab comparison), `stress.py`, `variants.py`, `choice.py`, `check_data.py <folder with fresh downloads>`, `last.py` (returns file). Logs: `data/stress.log`, `data/choice.log`.
