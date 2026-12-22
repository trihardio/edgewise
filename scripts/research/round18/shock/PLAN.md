# Crypto shock lab: plan (written 2026-12-22 before any test)

Windows. Events and overlays are chosen on data before 2024-01-01 (loaded cut there). Sealed: 2024-01-01 on, one read.
Contamination: the Flow Book was read once on 2024-26, Listing Decay Short on 2024-07 on, gap A on 2024-26. Those reads did
not look at any event below. An overlay read on 2024-26 is therefore a first look at the overlay, not at the base book.

Hour h is closed before a decision; the action trades at the open of hour h+1. Definitions fixed before the map:
- DOM+ / DOM-: BTC 24h return minus the 24h return of an equal-weight basket of the top 80 perps (yesterday's list), divided by its
  own standard deviation over the previous 90 days; crosses above +2.5 / below -2.5. DOMv+/-: same, volume-weighted basket.
- CASC- / CASC+: Binance BTC open interest falls 3% or more within 1 hour while BTC moves 2% or more down / up and hourly volume is
  3x its 30-day median. From 2020-09.
- LIQ: hour range divided by hour volume (median over the 80 coins, against its own median of the past 30 days) above 3 robust sigma.
- SWEEP- / SWEEP+: 20% or more of the 80 coins trade beyond their previous 72h low / high in the hour and close back inside it.
- PUMP / DUMP (coin level): hourly return of +8% / -8% or more and 6 or more of the coin's own 30-day hourly sigma, volume 10x its
  30-day median, taker share above .55 / below .45.
- VOL- / VOL+ (stand-in for unscheduled news): BTC hourly return below / above 5 of its 30-day hourly sigma.
- MACRO: CPI, NFP, FOMC release times on disk from round 13.
A repeat inside 24 hours of the last event of the same type is the same event.

Map first: sum of the base strategy's hourly net return over the next 24h, 72h and 168h, against all other hours, with
circular-shift luck (the whole event list moved by a random offset, 2,000 draws). Only then overlays: gross 0 (block and exit) for
24h or 72h; half is measured only for a type that helps at 0. Overlay costs: full taker cost to leave and to return, slippage
doubled when leaving. An overlay must beat the 95th percentile of the same off-windows at shifted times.

## Addendum (2026-12-22, after the Flow Book map and first 13 overlays on design, before any depth file was measured)
Coordinator's note, from the web lab: `bookDepth` has one design year (2023); liquidation files exist only for coin-margined
contracts, so the open-interest drop stays the main cascade measure. Kill rule taken over for the depth-collapse guard: it dies
unless Flow Book days and listing-short entries taken at low depth are worse than the others by more than 0.1R. The book has no R,
so its daily equivalent is set here as 0.1 of its daily standard deviation (about 0.09% of the account a day).
Low depth = quote value within 1% of price (both sides, last closed minute) in the lowest fifth of the past 30 days, same hour.
Depth collapse = that value 40% or more under its own median of the past 24 hours.
Correction before any depth file was measured: the web lab's kill line says bottom decile on 2023, so the judged cell is the lowest
TENTH of the past 30 days. The lowest fifth and the 40% collapse are shown beside it and cannot save the guard.
