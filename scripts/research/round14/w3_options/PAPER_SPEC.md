# Paper spec: V36, weekly iron condor on BTC and ETH when implied vol is rich (round 14, W3)

For the lead. Build only if the lead accepts the verdict in `report.md`. Nothing in `src/` was edited. Every API
call below is Deribit's public API (no key, no login), checked on 2026-12-11.

## The rule (exactly what was tested as V36)
- **When:** every Friday, decision at **08:00 UTC** (right after Deribit's 08:00 expiry), entry window 08:05-09:00
  UTC. If the check cannot run inside that window (Mac asleep), skip that week for that coin; never enter late.
- **Filter F2:** DVOL of the coin (BTC or ETH, each its own) at 08:00 UTC is **at or above the median of its own
  08:00 UTC values over the previous 365 days** (at least 90 days of history).
  - DVOL source: `public/get_volatility_index_data?currency=BTC&resolution=3600&start_timestamp=..&end_timestamp=..`.
    Rows are `[open_ms, open, high, low, close]`; the 08:00 value is the **close of the candle that opens at 07:00
    UTC**. The 365-day history = the closes of the 07:00-open candles of the previous 365 days. The API returns at
    most 1,000 rows and a `continuation` stamp; page backwards (see `src/edgewise/brief/challengers.py::dvol`), or
    keep a small daily cache.
- **Structure:** iron condor, one unit = sell 1 put at |delta| ~0.30, buy 1 put at |delta| ~0.10 (strike strictly
  lower), sell 1 call at delta ~0.30, buy 1 call at delta ~0.10 (strike strictly higher). Same quantity on all legs.
- **Expiry:** the next Friday, 08:00 UTC (7 days). Always listed on Deribit (weeklies run about three Fridays ahead).
- **Management:** none. Hold to expiry. (SL2x was tested as V37 and changed nothing in design and slightly less in
  validation.)
- **One position per coin at a time.** A 7-day hold entered weekly never overlaps itself.

## Choosing the strikes (entry)
1. `public/get_book_summary_by_currency?currency=BTC&kind=option` (one call per coin). Keep the instruments whose
   name carries next Friday's date (e.g. `BTC-18DEC26-50000-P`). Fields used: `instrument_name`, `mark_price`
   (in coin), `mark_iv` (%), `underlying_price` (the forward for that expiry), `bid_price`, `ask_price`,
   `estimated_delivery_price` (the index).
2. For each instrument: T = (expiry 08:00 UTC - now) in years; Black-76 delta on the forward:
   d1 = (ln(F/K) + 0.5 s^2 T) / (s sqrt T), s = mark_iv/100; call delta N(d1), put delta N(d1) - 1.
   (The same formula `src/edgewise/quant/vol.py` uses; `public/ticker` also returns `greeks.delta` per instrument.)
3. Short put = the put with K < F whose |delta| is nearest 0.30; wing put = the put with K below the short put whose
   |delta| is nearest 0.10. Calls likewise with K >= F. Skip the coin that week if any leg has no mark.

## Paper fill (the backtest's rule)
- Leg value in USD = `mark_price` x index (index = `estimated_delivery_price`, or `public/get_index_price`).
- **Sold legs fill at mark x (1 - h), bought legs at mark x (1 + h)**, h = the measured effective half-spread for a
  tenor under 10 days (prints, 2024-11 .. 2026-12, `out/calib_hs_pooled.csv`):

  | \|delta\| | 0-.04 | .04-.08 | .08-.15 | .15-.25 | .25-.40 | .40-.61 |
  |---|---|---|---|---|---|---|
  | BTC h | 0.212 | 0.086 | 0.065 | 0.046 | 0.030 | 0.017 |
  | ETH h | 0.183 | 0.099 | 0.060 | 0.045 | 0.029 | 0.017 |

  Also log the real `bid_price` / `ask_price` of each leg at entry, so the forward test can say whether the quoted
  book would have filled at least as well.
- **Credit** (USD per unit) = sum of sold fills - sum of bought fills.

## Fees (Deribit Fees page, support.deribit.com "Fees", read 2026-12-11, standard tier)
- Trading fee per leg per unit: **min(0.0003 x index, 0.125 x leg fill price)** (3 bp of the underlying, capped at
  12.5% of the option price; maker and taker alike). Charged on all four legs at entry. (Deribit's combo discount,
  which zeroes the cheaper direction's legs, is NOT assumed; it would add about +0.01R a trade.)
- Delivery fee at expiry, per in-the-money leg: **min(0.00015 x delivery price, 0.125 x intrinsic)**. Weekly options
  pay it (only daily options are exempt). Out-of-the-money legs pay nothing.

## Size (0.25% risk a trade, paper route)
- 1R per unit (USD) = max(put width, call width) - credit + entry fees + 2 x 0.00015 x max(short put K, short call K).
- **Quantity = floor(0.0025 x equity / 1R per unit, to 0.01 coin)**, the same on all four legs. On a 100,000 account
  that is 250 USD of risk. Skip if it rounds to 0.
- Real-account note: Deribit's inverse BTC options trade in 0.1 BTC steps and ETH options in 1 ETH steps
  (`get_instruments`: `min_trade_amount`); the 0.01 step exists on the USDC-settled linear options
  (`BTC_USDC-...`, `min_trade_amount` 0.01). With BTC near 47,000 a 0.30/0.10 7-day condor has a 1R of roughly
  2,500-4,000 USD per BTC, so 250 USD of risk is about 0.06-0.10 BTC: below the inverse book's 0.1 minimum.
  Paper can hold fractions; a real account would need the linear book or a larger risk.

## Marks while open
- At each daily check (08:05 UTC) and on screen: `get_book_summary_by_currency` `mark_price` x index per leg.
  Cost to close per unit = sum of sold-leg marks - sum of bought-leg marks (no spread on the display mark).
  **Open P&L = qty x (credit - cost to close) - qty x entry fees.** Open R = open P&L / (qty x 1R).

## Expiry and settlement
- Deribit options expire Friday 08:00 UTC and settle on the **delivery price** (a 30-minute average of the index up
  to 08:00): `public/get_delivery_prices?index_name=btc_usd&offset=0&count=5` (`eth_usd` for ETH), the row whose
  `date` is the expiry date. Read it any time after 08:00 UTC.
- Payoff per unit = sum over sold legs of intrinsic - sum over bought legs of intrinsic (put: max(K - P, 0); call:
  max(P - K, 0); P = delivery price).
- **Realised P&L = qty x (credit - payoff - entry fees - delivery fees). R = P&L / (qty x 1R).** Win = P&L > 0.
- Bookkeeping in USD (premium converted at the index at entry; settlement paid in USD at the delivery price), exactly
  as the backtest did. No collateral, funding or margin is modelled: the 1R is reserved.

## What to log per trade (for the forward report)
Entry time, coin, DVOL at 08:00 and its 365-day median, the shared regime label of the day before
(`scripts/research/round14/regimes.py` definition), forward, index, the four strikes, their mark IVs and deltas,
marks, bids and asks, fills, credit, fees, 1R, quantity; at expiry the delivery price, payoff, delivery fees, P&L, R.

## Forward-test rules (BRIEF_COMMON C) and what to expect
- 0.25% risk a trade. Stop at -5R total, or after 30 trades averaging below 0R. Promote at 30+ trades averaging
  +0.15R or better.
- Measured expectation (report.md): validation 2023-2026 (engine M) **+0.060R a trade, 71.3% won vs 64.9%
  break-even**, 167 trades; prints-priced 2024-11 .. 2026-12 (engine P) +0.118R, 86 trades. The bear cell (the
  market now) +0.176R; the mixed cell -0.110R. **The promotion bar (+0.15R) is above the validation mean**: the
  forward test will most likely end as "not promoted" unless the bear-market behaviour holds.
- Pace: F2 was on for 41% of the coin-Fridays since 2023 (both coins on 2026-12-04 and 2026-12-11); 42.7 trades a
  year for both coins together over 2023-2026, so 30 trades take roughly 8-10 months. F2 can stay off for months (none
  from January to late October 2023).
- About 1 trade in 10 loses the full 1R (17 of 167 in validation): a week when the coin moves past the 0.10-delta
  wing (examples: ETH 2024-05-17 ETF week, ETH 2025-05-02, BTC 2025-02-28).

## What the paper broker lacks today
`src/edgewise/forwardtest/broker.py` books single-symbol positions with a stop and a target on bars; it has no option
instrument (the Volatility Arbitrage note says the same, searched 2026-12-05). Needed: a four-leg option position
(legs, quantity, credit, 1R, entry fees), a Friday 08:05 UTC job (decide, pick strikes, fill, book), a mark from the
book summary, and a settlement step from the delivery price. Existing readers to reuse:
`edgewise.quant.optionsflow.deribit_book` / `edgewise.quant.vol._deribit` (book summary),
`edgewise.brief.challengers.dvol` (hourly DVOL). The delivery-price reader is new (one call).
