# more_venues, round 21: notes
- 24 Dec: lists.py (contract lists), fetch_px.py (daily candles Gate/MEXC/KuCoin perps + Gate spot), fetch2.py (1-minute bars around cascades, funding of the three venues, OKX and Gate ratios).
  Chain of downloads runs in the background, logs in data/px.log and data/f2.log; every job resumes.
- First map (p1_map.py): Gate and MEXC almost never have a liquid ($5m) perp for a coin that Binance, Bybit and Hyperliquid lack: 0.0 to 0.7 coins a day. The gain, if any, is a better
  funding rate for the same coin and less money on one exchange.
- p3_caps.py: caps per coin on Big Money Lean, results in data/p3_caps.txt.
- 07:55 p1lib.py matches the reviewer's cc.run (exact without swaps, 0.3% on one day with swaps). Live books (books_live.py): MEXC 8 bps at $5,000, Gate 16 on coins over $2m a day and 60 on thinner
  ones, KuCoin 40 and 300. Gate perp taker fee is 0.075%.
- p3_caps.py, p3_luck.py: a cap per coin does not improve Big Money Lean. Loss caps cost 2 to 6 points a year; sizing by volatility halves the return (24.5% against 54.6%). The best one
  (drop a coin that earned 3% of the account in 30 days) adds 2.6 points with a weekly t of 0.25, and choosing it from the past lost 8 points.
- p2_daily.py: Bybit's daily low or high is over 2% from Binance's on about 800 coin-days a year in 2025-26. Next: p2_map.py, p2_trade.py after data/m1 and data/idio are fetched.
- Next: p1_grid.py + p1_fail.py when fund_gate and fund_mexc are there; p1_spread.py (long and short perps, no spot); p3_wide.py and p3_gate.py when okx and gstat are there.
- 08:23 Part 2 done (p2_map, p2_trade, p2_ticks; 130 market-wide cascades, 4,549 coin-events). In the median coin the worst minute gap between Binance and Bybit is 0.30%, 1 in 20 over 2%, back to a
  quarter in 2 to 3 minutes. Trap: Bybit's minute open is always the close before it (100%), so "next minute's open" is the stale price: it shows +452 bps a trade at a 2% gap, the close one minute later +267.
  On single trades (36 coin-days) with 2 to 5 seconds delay: 1% gaps lose 15 to 25 bps, 2% gaps make 41 to 43 on 11 days. Resting orders hedged on the other venue lose 40 to 228 bps. Dead.
  Who gets filled: 6,354 bids 3% down fill on both, 274 only on Binance, 158 only on Bybit; the lonely fills bounce 3 to 5% in an hour, the common ones 0%.
- 08:38 Part 1: extra short venues add nothing to the rolling chain: old venues 15.5% a year, +Gate 15.8, +MEXC 15.7, both 15.7 (MEXC funding history only reaches back to early 2025). A cap of one third of the
  account per exchange costs 0.4 points a year since 2022 (10.0 to 9.6). Next: p1_fail (loss if one exchange fails), stress, spread between perps.
- p3_gate.py: lean on Gate's own prices, 59 coins a day, a day late, 0.275% a side: +46.4% a year, all 243 versions above 0. On coins Binance never had: 127 days only, t 2.0, all from 10 coins. Too thin.
- 09:08 Capped carry (old venues, Gate, Bybit and Hyperliquid at most a third of the account each, Binance free): 16.0% a year against 15.5 without; Gate's failure would cost 31% of the account on an average day
  (worst 43) instead of 42 (80). 2x costs 13.1. Shuffled signals -1.7 a year under T-bills, own +12.4. Perp against perp on five venues loses 3.6 a year.
- p3_wide: Gate alone on ranks 101-300: +18.9% (0.25% a side), OKX alone there +2.6. p3_three: OKX as a third vote lifts the average of 243 from 54.0 to 61.4 (t 1.95), the chain from 61.3 to 66.6 (t 0.7).
- OPEN: OKX stamps. Today day D = its hour 23:00, like Gate, but over the whole history OKX of D+1 correlates with Gate of D. p3_clock2.py tests every venue against price by half year.
  Until that is answered no OKX number may be claimed.
- 09:22 OKX clock solved (p3_clock.py, p3_clock2.py): rows up to about 13 August 2026 are stamped with the END of their day, later rows with the START. Round 20 read all of them as START, so its OKX numbers used a
  value one day old (not future data). p3lib.okx corrects it. Binance's all-accounts ratio stops moving against the same day's price from mid 2025 (rank correlation -0.5, then 0 to +0.13): its meaning changed.
- p3_final.py: Gate + OKX (GX) beats the other six venue sets; chosen from the past every half year since January 2025, always GX. Chain 61.8% a year, Sharpe 2.46, worst fall 13.5; 2025 +33.9, 2026 +92.9;
  2x costs 55.0; a day late 57.4. Correlation with Big Money Lean 0.55. Against Binance + Gate at equal risk +11 and +17 points, weekly t 0.9: not proven better. p3_check.py: delisted coins, fair luck test.
- 09:37 p3_listed.py: coins only when OKX trades them that day (dead ones included). Chosen from the past each half year among nine sets: Gate + OKX or Gate, on OKX's coins. +69.1% a year since January 2025,
  Sharpe 2.66, worst fall 11.1. The filter does NOT help Binance + Gate (18 of 60 random filters as good), so no veto for the paper book. Left: p3_off.py, p3_last.py, report.
- 09:50 DONE: report.md, trials.csv, returns_lean_okx_listed.csv, returns_carry_third_per_exchange.csv. returns_lean_gate_okx.csv and returns_carry_no_cap.csv are comparisons, not claims.
