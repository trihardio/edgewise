# crypto_new, notes (started 2026-12-24 ~15:20)
New free sources found and probed on day one:
- Gate contract_stats: forced liquidations (long/short USD) by coin, daily since 2023-10-11, 559 coins incl. dead. ALREADY on disk in round20/insider_crypto/data/gate; liquidation columns never used.
- Kraken Futures analytics (futures.kraken.com/api/charts/v1/analytics/PF_xxxUSD/<type>): liquidation-volume, aggressor-differential, long-short-info, open-interest, future-basis; since 2022-03.
- Bitfinex liquidations (v2/liquidations/hist) since 2019-07, one row per forced position; margin longs/shorts by coin (stats1 pos.size) since 2017.
- Binance bookDepth archive (um/daily/bookDepth) since 2023-01-01: resting orders within 1..5% every 30 s; ~450 KB a coin-day, so read only the first KBs of each zip.
- Binance COIN-M liquidationSnapshot 2023-06-25 to 2024-10-14; COIN-M metrics since 2021-09.
## 15:40
- **Follow the forced side (Gate liquidations), first look 2023-10 to 2026-12:** rank coins by (long liquidations minus short liquidations) / open interest over 7 to 30 days, buy the fifth where SHORTS were forced out, short the fifth where LONGS were. Net Sharpe 1.8 to 2.0, +50% a year, fall 13 to 19%, flat across windows 7 to 60 days and holds 7 to 28. Momentum on the same coins 0.4 to 1.1. Residual after 4 momentum windows, funding, volatility, crowd ratios: Sharpe 1.6. Weak in 2024 (0.8). Correlation 0.51 with Flow Book v2; weekly alpha over it only 6.5% a year (t 0.55).
- Guess from Binance open interest (falling OI x price direction) does not match Gate (rank corr 0.05): no proof before 2023 from there.
- Gate head counts: open interest per unit of volume +1.5 net Sharpe, open interest per user +1.1, all-accounts ratio (fade) known.
- Kraken: volume tiny (about $50k a day a coin), side must be guessed; follow-liq near 0. Fetch still running (fetch_kr.py day).
- Running: fetch_bfx.py (true sides, 2019-2023, the fresh proof), fetch_bd.py (book depth, first 14 minutes of the day).
- Kraken daily fetch done: 396 coins (dead ones answer). Deribit USDC option trades (SOL, XRP, AVAX, TRX, BNB, HYPE; from late 2024) being fetched into data/opt; o1.py reads them.
- Cousins of the forced side (signed volume, return x volume, sign counts) make 0.3 to 1.0 net Sharpe since 2023-10 and lost in 2022; the forced side less cousins and momentum still 1.7. The heavy queue is long (about 12 waiting): f1.py (yearly choice) and k1.py (Kraken) are waiting.
## 15:50
- f1.py, Forced-Side Book on Gate, 600 versions (window x scaling x hold x weights x coins): 98.8% positive, median net Sharpe 1.28. Yearly choice from the past, 2024-26: best 1 +46.6% (Sharpe 1.78, fall 12%), best 10 +36.5% (1.76), best 50 +32.5% (1.79). By year 2024 about 0, 2025 +60 to 79%, 2026 +48 to 66%. At 2x costs 20 to 25%, Sharpe 1.1 to 1.2.
- Kraken replication fails (net Sharpe -1.6 to 0.2): median coin trades $18k to 59k a day there and the side is guessed.
- Independent proof under way: t1.py on Tardis free first-of-month liquidation files (true sides, Binance, Bybit, OKX, HTX, Bitget, 2020-2026), b1.py on Bitfinex (2022-23 first).
- f2.py, positions held as sold (14 sleeves, 14 days each): +65.2% a year, Sharpe 1.94, fall 19.7%, green days 55%, weeks 62%, months 76%, worst day -7.6%; short stop +50%: +51.0%, 1.81, 17.0%; 2x costs +51.9%, 1.63. Ranks 51-200 +33.9%, 1.64. Without its 5 best coins +32.1%, 1.31. (This exact mix of 7, 14 and 30 days was picked after looking: the honest figure is the yearly choice above.)
## 16:10
- Tardis free first-of-month files (true sides): on BINANCE itself the fact holds before Gate's history. Formation day 1, book from day 2, 14 days, net of costs: +1.71% a month-book, t 3.2 over 84 months (2020-2026); before 2023-10 +1.21%, t 2.2; less the day's own return +1.54%, t 2.9. OKX +0.6% (t 1.3), HTX 0, Bybit +0.15% (t 0.3) and negative before 2023-10. Checking whether Bybit's sides are turned round in the files.
- Alt options on Deribit: selling the 7-day straddle at real sell prints: SOL +0.36% of spot (t 0.6, 108 weeks), XRP +0.73% (t 0.9), BNB +1.8% (t 2.2, 21 weeks), AVAX +2.0% (t 2.0, 19), HYPE -0.65%; 28 days lose. Dropped: about 0.3% a week and falling (2024 4.7, 2025 0.4, 2026 0.2).
- Sides checked (t2.py): long minus short share moves against the day's return on every venue and year (rank corr -0.3 to -0.7), so Bybit's failure is not a sign error.
- Book depth, half of the data (2023-01 to 2024-09, every 8th day): coins with more resting bids than offers FALL behind (5-date average within 2%, gross Sharpe of buying them -1.4, i.e. fade them). Depth for volume: nothing. Wait for all dates.
## 16:28
- Pooled first-of-month test (t3.py): Binance 14 days +1.84% (t 3.2, 76 months), Bybit +0.36% (0.6), OKX +0.35% (0.7), mean of the three +0.92% (t 2.1), 62% of months up. Gate with the same one-day formation makes only +0.25% on average over all days of the month, so the Binance figure is partly luck; the sign agrees.
- c1.py: with Flow v2, ML, Winner Picker, Miner and Big Money Lean at equal risk, weekly Sharpe since July 2024 goes 3.81 to 3.87 with the Forced-Side Book. Good alone, small help to the mix. Flow v2 half and half: 2.90 to 3.11.
- New venues (e1.py): after a Hyperliquid perp listing the coin (up 27% the week before) falls 2.9% against the market in the second day (t -3.7, 83 events on 57 days, all years) and nothing after that; only 11 events in 2025-26. Kraken Futures listings: nothing (265 events). Too thin.
- Running: fetch_cb.py + u1.py (Coinbase share and price gap by coin), fetch_bd.py (about 17:30), fetch_bfx.py (2022-23 by about 20:30).
## 16:45
- **Gate Crowd Book** (m1.py, f3.py): plain averages of four Gate facts: forced side (7, 14, 30 days), open interest per account holder, open interest for the volume, fade the all-accounts ratio. 270 versions, all positive, median Sharpe 1.88. No choice at all (average of the 270): +55.1% a year, Sharpe 2.38, fall 10.9%; 2024 +43, 2025 +65, 2026 +69. Yearly choice best 30: +42.1%, 2.10, 11.4%; 2x costs +33.1%, 1.72.
- Check on Binance's own numbers 2022-26 (s1.py): fading the crowd holds (net Sharpe 1.0, every year up); open interest for the volume does NOT (0.03, 2023 -1.4). So that fact is Gate-only or luck.
## 16:42
- f5.py, Gate Crowd Book held as sold (14 daily sleeves of 14 days, top 100 coins, fifths, 1x gross): +83.1% a year, Sharpe 2.44, fall 18.8%, green days 56%, weeks 62%, months 82%, worst day -7.4%; short stop +50%: +73.0%, 2.64, 14.3%, worst day -4.6%; 2x costs +71.8%, 2.19; a day late +81.2%; ranks 51-200 +49.9%, 2.12; without its 5 best coins +53.3%, 1.80. 44,836 sleeve trades, 53.5% won, +2.18% each. Shuffled coin labels: 95% at 0.51, best of 40 0.62.
- f4.py, honest search over all 118 Gate fact-directions, best 10 chosen each January: +26.5% a year, Sharpe 1.52 (2024 -14% after only two months to choose from, 2025 +50.5%, 2026 +55.8%).
## 16:50
- Same bet? No: closest book is Flow machine, 0.50 daily and 0.54 weekly. Five coin books at equal risk 3.81, with the Gate Crowd Book 3.91 (weekly Sharpe since July 2024).
- Gate's history today equals the file of 23 December (6 coins, 1,070 to 1,171 days; one open-interest value of AAVE moved). One request a coin, under 1 second, no key.
- Coinbase crowd by coin (285 coins, u1.py): coins dearer on Coinbase than on Binance do better, gross Sharpe 1.5, net 0.55 (7 days), but 2020 +3.0, 2021 +1.6, 2024 -0.4, 2025 -0.8, 2026 -0.6: gone. Coinbase share of volume rising: net 0.56 at best. Dropped.
- Running: fetch_gate.py (all fields) + g10.py (Gate takers); fetch_bd.py; fetch_bfx.py.
## 16:55
- f6.py: bitcoin at the same swings +1.5% a year (Sharpe 0.17), all 100 coins -7.1%, short all 100 +4.4%. t of the rolling mean 3.6. At 2x: rolling +95.8%, fall 21.8%; chance of being down by half in 3 years with half the edge 1.8% (held version 4.9%).
- Gate takers (g10.py, 631 coins, new field): follow them, net Sharpe 1.5 (3 days of net buying over open interest, held 14), the same thing as the taker fact of Flow Book on Binance. Testing it as a fifth fact.
- Bitfinex fetch crawls through May 2022 (Luna), about 500 rows every 1 to 2 hours of market time.
## 17:00
- **Hyperliquid by coin (h1.py), new:** coins with a high Hyperliquid share of volume against Binance beat the rest: net Sharpe 1.1 (gross 1.5), 2023 +1.6, 2024 +1.1, 2025 +1.0, 2026 +1.5. Coins with a big average trade there: net 1.0, 2023 +3.8, 2024 +1.1, 2025 +1.5, 2026 +0.7. Changes of either: nothing. Same idea as Gate's open interest per head: own what big accounts trade, short what small accounts trade. j1.py tests it against size, age, volatility, momentum and next to the Gate book.
- Gate takers as fifth fact: 2.36 to 2.46 but closer to Flow Book (0.49 to 0.54). Left out.
## 17:03
- j1.py: Hyperliquid share + trade size as a book: +27.1% a year, Sharpe 1.44, fall 12.5%, up every year (2024 +27, 2025 +33, 2026 +14); less size, age, volatility, funding and momentum still 1.47. Correlation with the Gate four only 0.28. All six facts: +61.3%, Sharpe 2.41, fall 10.1%.
- Next (y1.py): is it a rule about venues? Share of volume on dYdX, Kraken, Coinbase, Bybit and Gate, longer history.
## 17:12
- y1.py, share of Binance's volume by venue (30 days, top 100, fifths, 14-day sleeves, from each venue's first data): Hyperliquid net Sharpe 0.63 (2023 -1.2 when it had 25 coins, then 1.1, 1.0, 1.5), Kraken Futures 0.56 (2022-26), Coinbase 0.43 (2020-26), dYdX 0.19, Gate 0.44. All positive before costs (0.6 to 1.0): coins that trade mostly on Binance fall behind. Weak one by one.
- Next: j2.py, yearly choice for the Hyperliquid pair and for all six facts.

## 20:40 (third agent, after a cut-off)
- Read everything above and the files. j2.py finished (17:15): Hyperliquid pair by yearly choice 15.2% a year, Sharpe 1.09 (2x costs 0.66); six facts, yearly choice best 30, 43.3%, Sharpe 2.09, fall 13.3% (2x 1.64): no better than the four Gate facts (42.1%, 2.10).
- Restarted fetch_bfx.py (from 13 June 2022) and fetch_bd.py (November and December 2026 missing).
## 20:50
- **Gate's rows, checked against its hourly rows:** a daily row carries the date its day STARTS and its liquidations cover that whole day; open interest and account counts are those of the end of the day (hour 23). So using row t at the open of day t+1 is honest.
- **Wiring trap found: Gate's DAILY liquidation row is filled in one to two days late.** At 12:00 UTC on 24 December the row of the 23rd was 0 and the row of the 22nd held 53,251 of 2.06 million dollars. The hourly and five-minute rows are complete within minutes. A live book must add up hourly rows (720 rows for 30 days; Gate keeps about 2,000 hours, `from=` for older dates is refused).
## 20:58
- Panel check: the 21 coins the review of coin_books_2 missed are in our panel (all but FUSDT). Book depth: all 183 dates in; d1.py runs again.
- **Is it new? (v3.py)** weekly correlation of the Gate Crowd Book: Lean All Exchanges 0.31, Crowd Fade 0.21, Coin Pick Book 0.54 to 0.58, Flow v2 0.48, Winner Picker -0.21, Miner 0.33. Alpha over six older books together since January 2024: yearly Sharpe 1.18, t 2.2; since July 2024 with Lean All Exchanges too: 0.70, t 1.2. Half and half with Winner Picker 3.52 (from 2.20 and 2.24). The Forced-Side Book alone adds nothing to them (t 0.25).
- New free source: Coin Metrics community API has the estimated market value of 864 coins by day (never used across coins here) and Grayscale's trusts by coin. fetch_cap.py, w1.py (turnover, open interest against value, real supply growth), w2.py (trusts).
## 21:05
- **Gate Crowd Book, final numbers (z1_final.py, one netted book of the 30 versions chosen each January):** +43.2% a year, Sharpe 2.14, fall 11.3%; 2024 +36.8, 2025 +33.9, 2026 +59.2; 2x costs 35.2%, 1.81; five days late 40.0%, 2.03; chosen every quarter 50.2%, 2.34. **Without its 10 best coins 22.3%, Sharpe 1.29, and 2026 only +3.9%.** Bitcoin beta -0.07. All 11 full quarters up. 30 random versions: median 2.35, so choosing adds nothing: trade the average of all 270. Same weights on other coins, before costs: 95% at 0.86, best of 60 1.28, book 2.47.
- **Book depth, all 183 dates (every 8th day, 2023 to 2026):** many resting bids 1 to 5% below against offers above = the coin falls behind. Fading it: about 1.3 to 1.5 gross Sharpe, about 1.1 net. Next: years, residual.
- **Market value (w1.py, 2020 to 2026):** short the coins whose supply grew most over 180 days, own the ones that did not: net Sharpe 0.79 to 0.92 (2020 2.3, 2021 0.9, 2022 0.2, 2023 -0.9, 2024 1.0, 2025 1.2, 2026 1.1). Small, turnover, Binance open interest against value: nothing. High Gate open interest against value: +0.6 to 0.7 net, same as the Gate fact.
- Grayscale trusts (w2.py): new shares do not help the coin (-0.4 to -1.7); a rising premium 0.2 to 0.6 net since 2021, 1.1 to 1.4 since October 2024 (up to 28 coins). Thin.
## 21:12
- **Fresh proof found for the open-interest fact:** Tardis.dev's free first-of-month files hold Gate's open interest as it was recorded at the time since August 2020 (also Bybit, OKX, FTX, Binance, Bitget, HTX). fetch_gt.py reads the first 1.5 MB (about half an hour). Uses: (a) check that Gate's archive was not rewritten later, (b) test open interest for the volume from 2020 to October 2023, before Gate's own history starts. Gate's liquidations are there only from late 2026.
## 22:36 (fourth agent, after a cut-off at 21:12)
- Dropped by yearly choice: book depth ("fade the wall", 432 versions, best 10: 5.3% a year, Sharpe 0.40, -1.4% at 2x costs) and supply growth (216 versions, best 10: 3.8%, 0.35, -1.7% at 2x).
- Restarted fetch_gt.py (Gate's recorded open interest, from February 2021) and fetch_bfx.py (from 21 August 2022).
- **New fresh proof: the same rule on perps that trade on Gate but not on Binance.** Tardis's public symbol list names all 1,699 Gate USDT perps since 2020, 662 dead. 585 crypto ones are not in our panel; Gate still serves daily candles and statistics for dead ones (flat, volume 0, after the end). fetch_gx.py loads them into data/gx_crypto, stock perps into data/gx_stocks.
- The shared scratchpad is used by other labs too: scratch files live in scratch/ here.
## 22:40
- Market flush test: buy all coins after a day of heavy forced selling of longs (sum over all coins at Gate, top tenth of 120 days): +2.0% in the next 3 days, 48 events since November 2023, Sharpe 1.0, but -0.6 in 2026. Best of 72 versions, median -0.18. Dropped.
- Gate serves no candles for half of the dead perps, but its daily statistics keep the mark price (end of the day; median 0.25% from the close of the candle), taker sizes (volume, ratio 1.04 to candle volume) and last funding rate. The Gate-only panel builds prices, volume and funding from those, so the dead ones stay in.
## 22:46
- New free source: Tardis.dev's public symbol lists (fetch_lists.py, data/venues.parquet): from when to when each of 60 exchanges carried each symbol, dead ones in. Binance listing days agree with our bars (99% within 2 days). About 9,000 listings and 2,800 drops of our coins on 37 exchanges since 2019.
- ven1.py, 174 versions on the top 100, 50 and 200 coins, 2020 to 2026: new listings elsewhere, drops elsewhere, number of venues, net change, share of perps. On the top 100 never above 0.2 net Sharpe; best anywhere 0.68 (volume for each venue, top 200, last of many). Dropped.
## 22:52
- z2.py, the book without any choice of version (average of all 270): +46.7% a year at gross 0.81, Sharpe 2.50, fall 9.0% (2x costs 39.1%, 2.17); without its ten best coins 28.0%, 1.81. Sizing by calmness is worse (-6.7 points a year at equal risk, t -1.9); a cap of 2% a coin changes nothing (2.51).
- veto.py, the four-fact score used on books that already trade (their own engine, memecoins at 1% a side, November 2023 to December 2026, equal risk): making a position up to 50% bigger or smaller by the score adds 7.2 points a year to Big Money Lean (t 1.8), 6.7 to Miner All (t 2.6), 4.8 to Winner Picker (t 1.9), 4.0 to Flow v2 (t 0.8). Scores handed to other coins never reach it. Leaving positions out instead is weaker. In-sample facts, so it counts as a lead.
## 22:58
- **The fresh proof FAILS so far (gx1.py):** on 569 Gate perps that never came to Binance (443 of them dead) all four facts lose, before costs too: top 50 by volume, fifths, 14 sleeves: gross Sharpe forced -0.27, per head -1.21, open interest for volume -0.42, fade crowd -0.26, all four -0.60. Only 15 to 80 coins a day.
- But this sample is picked by the future: a coin that did well was later listed on Binance and is missing here. gx2.py does it properly: every Gate perp that is outside the Binance top 100 ON THAT DAY, those listed later included, plus an engine check (the original coins on Gate's own prices).
## 23:12
- gx2.py, the proper fresh sample (every Gate perp on days it was outside the Binance top 100, later listings included; Gate's own prices). Engine check: the original coins on Gate's prices give Sharpe 2.67, so the engine is right. **Fresh coins: all four together, gross Sharpe 0.63 (net 0.28) for Gate volume above 300k and outside the top 100; -0.09 outside the top 200; -0.14 when not on Binance at all.** The rule does not carry over to small coins. Open interest for volume (0.96) and fade the crowd (0.95) keep some of it, the forced side (0.06) and money per head (0.08) nothing.
- Waiting in the queue: bands.py (the rule by bands of Binance volume rank: does it hold in ranks 101 to 200, fresh coins on the same venue?), n1.py (Gate's recorded open interest since August 2020: all 77 months are in), gx1.py stocks (495 stock and index perps on Gate).
## 23:20
- **bands.py: the rule holds on fresh coins that trade enough.** Facts were found on Binance ranks 1 to 100. Ranks 101-200 (median $6m to 15m a day): gross Sharpe 1.89, net 1.45, +30.2% a year, fall 13%, 2024 +1.4, 2025 +1.2, 2026 +2.2 (Sharpe by year), all four facts positive alone (1.16 to 1.62). Ranks 151-200 alone (never in any version of the grid): net 1.20. Ranks 201-300: net -0.04. Bands are nearly unrelated (0.1 to 0.4), so this is separate evidence. Together with gx2.py: works in the 200 most traded perps, not below about $5m a day.
## 23:26
- **Gate's archive against what was recorded at the time (n1.py, 15,373 coin-months):** rank correlation of open interest 0.99 or more in every month, so nobody rewrote it. But the archive counts both sides until 31 December 2024 and one side from 1 January 2025 (exact factor 2, all coins), and about 8% of coins (ICP, FIL) stand 4.5 times too high throughout. Harmless for a ranking on one day; a live rule must not compare across that date.
- **Open interest for the volume fails before Gate's own history:** August 2020 to October 2023, monthly books on recorded open interest: net Sharpe -0.89 (t -1.9, 39 months). It also gave nothing on Binance's own numbers 2022-26 (s1.py). So it leaves the book. final3.py does the three facts that are left: forced side, money per head, fade the crowd.
- Gate's 495 stock and index perps: about 25 a day with 100k of volume, 2026 only; no fact works (all four: gross Sharpe -0.9 to +0.3). Too short to judge, dropped.
## 23:34
- **final3.py, the book to trade: three facts (forced side, money per head, fade the crowd), 168 versions, all positive, median Sharpe 1.85.** Yearly choice of 30: +44.9% a year, Sharpe 2.12, fall 11.4%, 2024 +26.4, 2025 +39.6, 2026 +71.1; 2x costs 36.0%, 1.77; a day late 44.4%; without its 10 best coins 23.1%, 1.34 (2026 +10.8). No choice at all (average of the 168): +46.4%, 2.66, fall 8.8%. Fresh coins (ranks 101-200), fixed rule: +41.0%, 1.78, fall 11.2%, 2024 +13.8, 2025 +36.0, 2026 +80.0; 2x costs 28.7%, 1.33; lasting random ranks in the same coins: best of 60 0.98.
- Next: same.py and alpha over the older books for returns_gate_crowd3.csv; b1.py on Bitfinex (January to November 2022 is in); report.md; hand in.
## 23:37
- held3.py, three facts held as sold (14 daily parts of 14 days, top 100, 1x): from January 2024 +92.3% a year, Sharpe 2.42, fall 17.2% (this exact mix was not chosen from the past); short stop +50%: 2.45, fall 13.4%; 42,453 part-trades, 53.0% won, +2.23% each, won +19.4, lost -17.1, worst -710% (a short; 1.3% of the account). Trading only every 14th day: 78 to 110% a year over the 14 start days, Sharpe 1.94 to 2.41.
- v4.py: closest live book is Flow v2 (0.55 daily, 0.59 weekly). Alpha over six older coin books together: t 1.4; half and half with Winner Picker 3.39.
- **b1.py, Bitfinex's real forced positions, January to December 2022, 39 coins: following the forced side LOSES** (net Sharpe -0.4 to -1.2 over all windows, -17 to -25% that year). With Bybit's first-of-month failure this means the forced side is not proven before Gate's history.
- Running: f4q.py (facts themselves chosen from the past, yearly and quarterly), sign check of Bitfinex.
## 23:39
- Bitfinex signs checked (forced-long share against the day's return -0.46; -3.6% on days when mostly longs were forced): its failure in 2022 is real.
- **f4q.py, the strict chain (which of all 118 Gate fact-directions to trade is itself chosen each January from the past, best 10, one netted book): +32.1% a year, Sharpe 1.78, fall 11.8%; 2024 -9.0 (only two months to choose from), 2025 +57.0, 2026 +60.6; 2x costs 22.8%, 1.33. Chosen each quarter 37.1%, 1.82.** Best 5, 20: 28.9 to 30.3%, 1.47 to 1.87. This is the number to claim; the three-fact book (44.9%, 2.12) had its facts picked with hindsight.
- Last step: strict_final.py (leave-outs, shuffles, the same choice traded on ranks 101-200), same.py, report.md, hand in.
## 23:43
- strict_final.py done: strict chain 32.1%, Sharpe 1.78; same choice on ranks 101-200 20.9%, 1.47; without its 10 best coins 7.0%, 0.54; random facts best of 25 1.54. report.md written. fetch_bfx.py stopped on purpose at December 2022 (Bitfinex already failed). **Lab finished.**
