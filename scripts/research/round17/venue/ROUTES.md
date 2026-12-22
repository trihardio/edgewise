# Venue lab: routes and kill rules (written 2026-12-22, before any run)

Common terms. `r(d)` = funding stamps paid in (d 00:00, d+1 00:00] UTC. The signal at 00:00 of day d uses stamps up to and including
d 00:00; the position is opened after that stamp and does not earn it. Costs a round trip, both legs: alts (5+5.5+10+10) x 2 = 61 bps,
majors 29 bps for Binance against Bybit. "Edge" = funding difference collected + change of the price gap between the legs, per trade.
Design ends 2024-01-01 (Binance, Bybit). Hyperliquid 2023-05 to 2026-11: design to 2025-03-01. Binance USDC perps 2024-01 to 2026-11:
design to 2025-06-15. Choose on odd quarters, check on even.

| # | Route | Who pays, and why | Kill rule |
|---|---|---|---|
| 1 | Same coin, Binance perp against Bybit perp, short the richer funding | Leveraged longs who stay on one exchange and do not compare the fee; each venue's own crowd | After entry at a trailing spread, the next 7 to 14 days' edge is under 2x the round trip in odd quarters for every threshold with 100+ trades |
| 1h | Binance perp against Hyperliquid perp | Hyperliquid's crowd is long-biased and its cap is loose | Same, on its own design half |
| 2a | Short dated future, long spot, held to delivery (USDT-margined) | Leveraged longs who want exposure without paying floating funding | Net annual return on full capital under 5% (a T-bill) in odd quarters |
| 2b | Same with the coin itself as margin (coin-margined quarterly, 1x, cannot be liquidated) | As 2a; US and Asian holders without USDT credit | Same |
| 2c | Fixed against floating: short the dated future and hold the perp, or the reverse, by which one is richer against trailing funding | Dated price is slow to follow funding | Edge under 2x cost, or sign flips between odd and even quarters |
| 2d | Same expiry on Binance and Bybit, sold where dear and bought where cheap, held to delivery | Segmented venues | Gap at entry rarely above 2x cost (under 20 trades in design) |
| 3 | USDC-margined perp against USDT-margined perp, same coin and exchange | USDC books are thin and have other users | Edge under 2x cost in odd quarters |
| 4 | Rotation: a book of the N richest spreads over all venues, switching only when the expected gain pays the switch | As 1, 1h, 3 | Book's net return on full capital under 5% a year in odd quarters |
| 5 | (own) Route 1 or 1h entered only when the dear-funding leg also trades above the other leg, so the gap closing pays the entry | Same crowd, both symptoms at once | Not better than the ungated rule in odd AND even quarters |
| 6 | (own) Rolling cash-and-carry: at each roll pick the richest of near quarter, far quarter and coin-margined perp | As 2b | Not better than always-near in odd and even quarters |

Order: 2 and 1 first (longest history), then 5 and 4 on what survives, then 1h, 3. A dead route is not varied more than five times.

Added 2026-12-22 after the first map of route 1 (design only), before running them:

| 7 | (own) Carry against noise: enter only when the trailing spread is large beside the normal daily wobble of the price gap | As 1; targets the share of green days, not the mean | Green-day share not better than ungated in odd AND even quarters, or net a trade falls |
| 8 | (own) Best pair of three venues (Binance, Bybit, Hyperliquid): short the dearest, long the cheapest | As 1 | Only if 1h passes its own kill rule |
| 9 | (own) Coin-margined perp against USDT-margined perp of the same coin, both on Binance (one account) | Coin holders who lever their own coins against USDT traders | As 3 |

## Where each route ended (design windows only)

- 2a dead: best odd-quarter return 2.9% a year on full capital (kill: 5%). Every trade wins, but the gap is wide only when the market is euphoric (2021).
- 2b dead: best odd quarters 4.35% (even 9.4%, 2021 = 14.9%, 2022-23 = 3 to 4%). Wins 100% of trades held to delivery, green days 52 to 58%: the gap wobbles more a day than it pays.
- 2c dead: +5.6 to +9.9% in odd quarters, -2.5 to +0.1% in even ones. Coin-margined version zero.
- 2d dead: the Binance quarterly was 56+ bps from Bybit's at some hour in 19 of 22 contracts, for over 1% of hours in 11; at most 19 trades, about 2% a year at best.
- 6 not built: it stands on 2b, and the archive's coin-margined funding starts 2022-07.
- 3 dead: at 8 to 16 bps a day of trailing difference the next 14 days pay 35 bps against 59 to 61 bps of cost; almost nothing above 16. Bybit's USDC perps before 2024 are three to five majors, too few trades.
- 9 dead: 21 bps against 60; odd quarters negative in the widest bucket.
- 1 alive, narrow: at 16+ bps a day the next 14 days pay 122 (odd) and 126 (even) bps. Thin outside 2021.
- 5 alive: entering only when the dear-funding leg also trades higher raises both halves and cuts the drawdown.
- 7 alive: trailing spread of at least one daily wobble of the gap raises the win rate in both halves at the same return.
- 1h alive, the strongest: at 16+ bps a day the next 14 days pay 160+ bps in both halves against 59.

After the sealed reads (2026-12-22):

- 1 with 5 and 7 (book A) dead: sealed +2.7% a year, 44% wins. The big spreads of 2024-26 come from short squeezes and are gone in days.
- 1h (book B) dead: sealed +0.3% a year on 9 trades. The gap between Hyperliquid and Binance funding closed in 2025.
- 4 not built: book slots were 34% (A) and 6% (B) full in the sealed window, so there was nothing to rotate between.
- 8 not built: it stands on 1h.
