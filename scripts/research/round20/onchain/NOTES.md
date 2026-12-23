# onchain lab, running notes

## Done in the first run (before the connection dropped)
- Coin Metrics clock: day d is public 1.5 to 5.5 h after it ends (max days late a few times a year). Signals wait one more day (LAG 2).
- Dated copies of the Bitcoin file 2021-2025: MVRV, addresses, tx, hash rate, fees never revised. Exchange inflow and outflow WERE revised (median 5 to 35% off
  today's figures, up to 740%). Address count with balance off by about 1%.
- BTC timing (s1, s2): rolling choice of 2,528 on-chain gates: Sharpe 1.36 with 30 averaged, price-only gates 1.37, plain trend 1.31. Placebo mean 1.15, 90th pct 1.28.
  On-chain adds nothing to price gates. ETH: 0.84 to 0.95 against 0.97 for price gates and 0.86 for trend.
- Crypto stocks (s3): 112 state looks, no |t| above 1.8 beyond beta to BTC. Dead.
- Alt basket and round 19 rotation (s4): 14% of chain states have |t|>2 on the rotation, most are price in disguise (MVRV against its mean).
- Stablecoin tide (s5): on top of trend BTC 40.1% v 44.5%, ETH 43.9 v 42.1, alts 26.4 v 23.9, rotation 56.9 v 67.1. Jumps with the lag. No gain.
- Coin picks (s6), only 27 coins loaded: tx count 30 v 365 days long-short +15.8%/y, Sharpe 0.84, both halves up. Needs the full coin set.

## Second run
- web.py + net.py downloads, resumable: fetch_cm.py (coins), fetch_llama.py (chains), fetch_cex.py (coins held by each exchange, new data).
- All 98 Coin Metrics coins loaded (72 trade on Binance). s8: long busiest, short quietest chains: median Sharpe -0.20 over 96 versions, rolling -5% to -10% a year. The 0.84 of the
  first look was the 27-coin sample. Dead.
- s13: coin trends with rising active addresses do better than those with falling ones (Sharpe 0.85 v 0.36 at 7/90 days, t 2.3 inside the trend), but no better than the trend untouched, and the
  rolling choice lost money from 2022. Dead as a book.
- s12: ridge model on 72 coins, price only +5.6% a year (Sharpe 0.41), chain figures only -2.1%, both +3.3%. Chain figures add nothing.
- s10: warnings before falls of 10% and 15%: best of 115 alarms 40% against 36% expected from luck. Selling trend on the alarms cut 44% a year to 17% or less. Dead.
- s14: 88 exploits with a tradable coin: no drift after the first day (t under 1). Dead.
- s9 on OKX only: per coin in and out flows lose; stablecoins arriving over 30 days: BTC t 2.7. Repeat with more exchanges.
- s11: chain ecosystems by stablecoins, DEX volume, value locked: long-short mix 0.60 Sharpe, nothing beats equal weight long only.
- **ETF flows (s7, s15-s19, s21): the lead.** Spot bitcoin fund flow of US day d leads BTC, ETH, SOL and 20 of 20 large coins over the next 24 h (ETH +61 bp up v down days, t 2.4). Same on three publishers.
  Live and free: https://etfs.llama.fi/flows had 22 December at 03:54 UTC on 23 December. bitbo.io and bitcoin-data.com are 2+ days late.
  The futures fund BITO (from 2021, ProShares' own csv) points the OTHER way, so the idea has no fresh support outside 2024-2026. Fading BITO: +15% a year, mostly 2022, not robust.
- s21, s23: ETF flow follow. Rule as I would trade it (average vote of five definitions, BTC, ETH, SOL, entry 08:00 UTC, held to the next figure): +59% a year since March 2024, Sharpe 1.18.
  But the procedure that must choose everything itself (648 versions) made only +11.5% a year in 2025-26 (best 10), +25.5% (best 1); 10% of time-shifted flows did as well. Entry after 16:00 UTC loses. MOONSHOT.
- s25: dollars (stablecoins) arriving at exchanges as a BTC or ETH size dial: 30 days looks great (47% a year), 60 days 12%; rolling choice is below plain trend. Dead.
- **Exchange drain (s22, s24, s26-s28): the best find.** Coins whose balance on exchanges shrinks over 30 to 90 days against coins piling up there. 63 versions over 5 exchanges, rolling half-year choice from 2024:
  +15.3% a year at 1x on perps with funding, Sharpe 1.62, worst fall 8.4%, all three years up (+25, +14, +7), 0 of 40 name shuffles as good. After BTC, alts, low volatility, momentum, size: +10% a year, t 2.2.
  Mostly Bybit (Sharpe 1.8 alone), Bitget 0.9; HTX 0, OKX -0.4, Bitfinex -0.3. Gate, loaded after the rule was fixed: +5%, 0.5.
- chk_cex.py: from mid 2024 coins that died later are covered as well as living ones; in 2023 less (7% v 41% in the $3-10M band). Token lists grow in steps, so history was recorded as it went, not refilled.
- Still loading: KuCoin, Crypto.com, Binance (large). Rule for them is fixed: 60-day net flow over balance, thirds, 21-day sleeves (s24 prints FRESH).
- Final (s27 to s30, report.md): drain with eight exchanges, daily rebalancing paid: rolling +10.1% a year, Sharpe 1.08, worst fall 9.4%. By exchange (fixed rule): Bybit 1.8, Bitget 0.9, Gate 0.5, KuCoin 0.4, HTX 0,
  Bitfinex -0.3, OKX -0.4, Crypto.com -0.9. ETF flow: rolling best 10 of 648 +9.5%, average of all +24.5%, hand-written rule +57.5% (hindsight).
- Left to do: Binance balances (`fetch_cex.py binance-cex`, stopped at 6.6 MB, 12 KB/s), then s24 (prints it as FRESH) and s27. Save weekly copies of the balance files to measure corrections.
