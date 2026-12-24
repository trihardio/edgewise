# Lab coin_books_2: make the coin books better (24 December 2026)

**Answer.** One book gets clearly better: Big Money Lean. Read each exchange on its own (Binance, Gate, OKX, a third each), trade a coin only when the change is worth its cost, and keep the do-not-hold list.
Rolling, July 2024 to 22 December 2026, 1x, 1% a side on memecoins: **41.9% a year, Sharpe 2.19, worst fall 11.1%**. The live rule on the same days and costs: 45.6%, 1.68, 17.5%.
Holding for 28 days, letting winners run, funding-rule notices and the own-jump fact do not work. 5,120 versions (`trials.csv`).

## 1. Lean All Exchanges (WIN as a change to a live book, not a new bet: 0.92 daily with it)
| 1 July 2024 to 22 December 2026, same days | a year | Sharpe | fall | gain over live at equal risk | 2x costs |
|---|---|---|---|---|---|
| Live rule (ranks of Binance and Gate added up, every coin traded daily) | 45.6 | 1.68 | 17.5 | | 29.5 / 1.19 |
| + band: trade a coin only when it is over 0.1% of the account from its target, times its cost / 0.15% (memecoins 0.7%) | 51.5 | 1.87 | 16.1 | +6.6 (t 3.2) | 40.6 / 1.55 |
| + do-not-hold list of round 21 | 58.1 | 2.03 | 16.0 | +12.7 (t 4.4) | 47.2 / 1.73 |
| Three separate reads instead, band and list, fixed band | 49.5 | 2.51 | 11.1 | +32.0 (t 3.4) | 41.8 / 2.18 |
| **The same, band chosen every half year from the past (the claim)** | **41.9** | **2.19** | **11.1** | **+19.0 (t 1.9)** | 38.3 / 2.12 |

- **By year:** second half of 2024 0, 2025 +36, 2026 +75. Without 2026: 22.8%. A day late: 43.8%, Sharpe 2.30. Fourth quarter of 2026: +1.1%.
- **Green:** 54% of days, 62% of weeks, 80% of months; worst day -7.1%.
- **Luck:** the same weights on other coins of the day: Sharpe 0.00 on average, best of 60 1.74, the book 2.84 (all before costs). Bitcoin at the same swings: -3.5% a year.
- **Why three reads help:** the leans of the three exchanges are only 0.33 to 0.57 correlated, and nobody can say ahead which is best. Choosing the exchange each half year made +2 to +4 points over the live book (t 0.2).
- **Both live lean accounts in one** (Binance + Gate, and Gate on OKX's coins, half each): 61.5%, Sharpe 2.67, fall 11.4 (rolling band), 50.9% at 2x costs. MOONSHOT: the OKX half was picked in round 21 after seeing these years.
- **Fresh days:** the lean rule on Binance alone, December 2022 to October 2023, before the first day round 20 used: +20.5% a year, Sharpe 1.58, +12.7% at 2x costs.
- **Weak spot:** without its 10 best coins (LAB, PIPPIN, BEAT...) 11.2% a year is left, without three 29.4%. Plan on 10 to 25% a year.
- **OKX trap:** OKX gives no past for coins it dropped (10.5 of 80 coins a day in 2024-25). Having a value predicts nothing (-7 bps a day, t -0.3), and Gate read on OKX's coins in its place gives the same (Sharpe 2.55 against 2.47).

## 2. Crowd Fade (MOONSHOT, 0.75 with the live lean, so the same bet with a longer proof)
The top traders' half of the lean earns nothing on Binance (-13.8% a year alone). Standing against the small accounts earns it. With that ratio alone, Binance and Bybit go back to 2022.
Each January the 20 best of 720 versions, one account, list and band: **41.9% a year, Sharpe 1.89, fall 17.2%**, 2023 to 2026: +29, +10, +54, +84. 2x costs 35.3%, without 2026 29.8%, a day late 40.2%.
Green 54 / 59 / 71% of days, weeks, months. Bitcoin at the same swings 11.2%. Other coins: best of 40 1.33 against 2.07. All 720 averaged made +2% in 2022. Without its 10 best coins 11.8%.
The idea came after seeing 2023-26, so only the choice of version is blind. Beside Lean All Exchanges it adds little: Sharpe 2.19 to 2.31.

## 3. Binance's all-accounts ratio: what changed in 2025
- **Not our data and not the clock.** The live answers equal the archive on 11,095 coin-days (gap 0.0000), and price and ratio of the same archive row show the same break.
- **It is Binance alone, and small coins alone.** Same-day rank correlation of ratio and price outside the 20 largest coins: -0.5 until 2024, -0.2 in spring 2025, 0 by July, +0.1 to +0.2 in 2026. BTC, ETH, SOL, BNB and BCH never changed. Gate stayed between -0.1 and -0.2.
- **What moved:** the small coins' ratio fell from about 2.8 longs per short account in January 2025 to 1.6 in May and 1.0 to 1.15 in 2026, and fell in 65 of 73 coins, coin by coin over months, not on one day. So many new short accounts came to Binance that do not sell into rises.
  Who they are cannot be seen from outside. Spot-listed or not, old or young: the same.
- **Does it hurt the live book? Not so far.** Binance's lean made Sharpe 4.5, 4.8, 1.3, 3.6 and 0.0 in the last five quarters, more than before the break. But it is a different bet now: it used to lean with the 7-day price (+0.2), now against it (-0.15). Another reason not to rest on one exchange.

## 4. One memecoin cost: what each book earns
71 of 682 perps are memecoins, 3 to 15% of the trading. "Measured" = a 5,000 dollar order in the live order books of 24 December: 15 bps a side in the middle memecoin, 28 for nine of ten.

| % a year (Sharpe) | as tested | 1% a side | measured | 1%, all costs doubled |
|---|---|---|---|---|
| Flow Book v2 | 43.0 (2.50) | **39.0** (2.31) | 43.1 | 29.7 |
| Big Money Lean | 45.2 (1.76) | **37.4** (1.51) | 45.0 | 22.7 |
| Listing Short 2 | 33.1 (1.34) | **33.1** (1.34) | 35.7 | 26.4 |
| Team & Fund Exit | 31.3 (1.53) | **27.9** (1.39) | 31.4 | 20.7 |
| Flow Machine | 31.9 (1.87) | **27.6** (1.65) | 31.9 | 17.2 |
| Winner Picker | 24.6 (1.73) | **21.9** (1.57) | 24.4 | 14.8 |
| Miner All | 21.5 (1.39) | **17.1** (1.14) | 21.5 | 3.9 |
| ML Book | 17.0 (1.61) | **15.0** (1.43) | 16.9 | 8.6 |
| Failed-bounce Short | 17.1 (1.08) | **14.6** (0.95) | 17.2 | 8.8 |
| Unlock Jump Short | 8.2 (0.66) | **8.2** (0.66) | 8.4 | 7.0 |
| New-venue Fade | 8.9 (0.65) | **7.1** (0.54) | 8.8 | 2.5 |

**Advice:** keep 1% as the stress test and charge 0.15% to 0.30% on paper. On a crash day nothing is enough: on 11 October 2025 the middle reading for 1000PEPE was 22,000 dollars within 1% of the price, against 4 million that February.

## 5. What failed (all at equal risk, same days, 1% memecoins)
- **Hold 28 days instead of resizing:** Flow v2 -4.4 points a year, Winner Picker -11.4 (t -2.5), Miner All -4.9. Same holding times but never resized: Flow v2 +1.9 (t 1.0), Picker -7.8 (t -2.3), Miner about 0. The doubling in round 21 belonged to that one book.
- **Let winners run:** up to 3x the target, or kept until 10 to 35% off the best price: 90 exit versions, average -0.1 to -8.9 points, 6 above zero, best +1.1 (t 0.4).
- **Funding-rule notices:** the coin does lose 13.8% in a week, but the short pays 14.6% funding: -4% to -56% a trade. The same on 275 switches to a faster clock. Binance's Telegram channel carried 4 such notices in nine years, so it has no live source either.
- **Do not short coins whose shorts just paid a lot:** -1.3 to 0 points in six books, no better than random bans.
- **Own-jump fact in a daily book:** 32 versions, best +5.3% a year, Sharpe 0.41. No new mining run.
- **Miner All with the band:** +2.9 (t 2.2) with a fixed band, but -1.8 when the band is chosen from the past; +7.5 (t 2.1) at 2x costs. Not proven. **Winner Picker with the band:** -1.6.
- **Steady-swing sizing:** Lean -14.0 (t -2.1), Miner -4.2, Picker -3.7, Flow Machine +4.1 (t 2.2, one of four, not claimed).
- **Flow v2 reading the crowd on four exchanges:** +0.6 (t 0.6).

## What could break it
Fills in pumped coins at 04:00 UTC; an exchange that stops publishing its ratio; a change like Binance's on Gate; the pumps of 2025-26 ending. The list, the 243 versions and the mix were all designed with 2024-26 in view.

## Live source
All three ratios are already stored every day in `data/cache/lean_okx/ratios.parquet` (Binance `futures/data`, Gate `contract_stats`, OKX `rubik`; free, no key). Loan rates and unlocks: the live `coin_ban` module.
The live Lean has no band today (`flow_book.trade_to` goes to every target). Crowd Fade needs one more reader: Bybit `v5/market/account-ratio`.

## Files
`sim, held, books, crowd` (engines) · `panel, b0_build, b1_lean, c0_crowd` (data) · `a1` to `a6`, `b2`, `e1`, `v1`, `j1` (the live books) · `r1` to `r5` (the ratio) · `c1` to `c5`, `o1` (Lean, Crowd Fade) · `f1, f2` (funding) · `m1` to `m3` (costs) · `z1, z2, z3` (results) · `t_trials`.
