# Phase 2, crypto: deviations from PHASE2.md / BRIEF.md (each written before the result it affects)

## D0. Lead's deviation (fixed by the lead before any run)
X2 (Listing Decay Short) uses a later cut than PHASE2's 2023-01-01, because round 7 designed it on data up to 2024-06:
design = entries before 2024-07-01 (choose = odd calendar quarters Q1/Q3, check = even Q2/Q4), final read =
2024-07-01 on. v0's figure on that window is already known from the ledger (holdout 239 trades, +0.201R, point-in-time
top 250); the all-coin v0 here differs because the universe is wider. Both are reported. X1 keeps PHASE2's slices
(design before 2023-01-01, choose odd months, check even months, validation 2023-01-01 on).

## D1. X1 v0 = W2 F1 V01 (30-minute marks), not a 15-minute-mark version (2026-12-21T18:40Z)
W2's `params/` holds V01, V08 and V14, all with 30-minute marks; none has 15-minute marks. W2's own design table has
V01's 15-minute sibling V02 at -0.094R against V01's -0.069R, so by the lead's rule ("the one with the higher design
mean R") v0 = V01. It runs on 15-minute BARS for every coin (a 30-minute mark is every second 15m bar close). V08 (US
13:30 anchor) and V14 (Monday gate, a cell pick on W2's design data) are not v0.

## D2. X1 fill on 15m bars (2026-12-21T18:40Z)
W2 fills at the open of the 1m bar after the decision minute (one 1m bar of latency). On 15m bars the first price after
the decision is the next 15m bar's open, i.e. the decision minute itself, one minute earlier than W2. Measured gap on
BTC/ETH/SOL design (`out/prove_x1.json`, W2's costs for all three): 8,486 trades vs W2's 8,465, 8,323 matched on
coin, decision time and side (98.3% of W2's); mean R -0.0732 vs -0.0688 (all), -0.0740 vs -0.0735 on matched trades;
same exit reason on 98.9% of matched trades. The 15m run is 0.004R worse than W2's 1m run.

## D3. Coin classes for slippage (2026-12-21T18:20Z)
PHASE2 names three slippage tiers (majors 2 bps, alts 10 bps, memecoins 100 bps a side). The repo has no exchange-coin
meme list (the engine's `crypto_tier` calls every coin except BTC and ETH an alt). Memecoins here = base tickers whose
largest-market-cap CoinGecko coin is in CoinGecko's "meme-token" category (public API, fetched 2026-12-22, top 2,500
coins + 1,000 meme-category coins; cached in `data/coingecko/`). It is a snapshot (not point in time) and matches by
ticker: a ticker shared by a larger non-meme coin stays an alt; a small project that shares a meme ticker can be
miscounted. This charges meme coins more than the official engine would.

## D4. X2 listing day per coin (2026-12-21T18:20Z)
Binance coin: first daily bar of its Binance spot USDT pair (spot archive cache, names tried as the live
`_spot_start`); a Binance perp without a Binance spot pair never trades (the live rule). Bybit-only coin (lead's
definition for this phase): its first traded Bybit bar (`first_traded_bar` in p2_data/universe.csv). The live code would
read a Binance spot pair for a Bybit coin if one exists; the lead's definition is used instead.

## D5. X2 real funding timing (2026-12-21T18:20Z)
The engine charges a flat 0.01% per 8h by held hours. With real funding, stamps in (entry, exit] are charged on the open
quantity (a short receives positive rates). An exit or the half-off inside a day is stamped at 12:00 UTC of that day
(daily bars do not say the hour); an exit at the open at 00:00. Reconciliation with the engine uses the engine's flat
funding (`prove_x2.py`), the results use real funding.

## D6. 2x costs (2026-12-21T18:20Z)
2x doubles taker fees and slippage (and the 0.01%/8h fallback where it is used). Real funding is a cash flow, not a
cost estimate, so it is not doubled (as W2 f1lib).

## D7. The score halts (2026-12-21T18:50Z, before pass 1)
The fixed score is the demo account under config/risk.yaml, whose 15% drawdown halt stops all trading. A rule that
loses on average (X1 v0 on Binance test data: about -0.13R a trade) hits the halt within its first few hundred trades
of a slice, so its return a year then measures only the first weeks of the slice. The score is kept as fixed (a pass is
judged on it); the no-halt demo return is reported beside it for reading only, never to pick.
