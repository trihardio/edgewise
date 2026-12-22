# Review of lab "events", round 19 (2026-12-22)

Each rule was rebuilt from its description and the raw bars before the lab's code was opened. All three effects are real in the data.
None is a finished money machine: each depends on one good year.

| Claim | Lab: CAGR, Sharpe, max drawdown | Own rebuild | Verdict |
|---|---|---|---|
| New-venue listing fade | 15.5%, 0.94, 21.7% | 18.1%, 1.02, 22.5% on the same coin list; **8.9%, 0.65, 22.5%** with delisted Upbit coins added | WEAKER number, real effect |
| IDX event book, 2024-26 | 31.2%, 1.71, 30.6% | 32.5%, 1.88, 24.3% | HOLDS as a moonshot |
| Cascade rebound | 12.9%, 0.68, 27.2% | 14.0%, 0.71, 32.3% | HOLDS as a moonshot, thin |

## New-venue listing fade
- Events: 411 in the rebuild, 410 in the lab, 410 shared. The extra one is 1000000BOB, a different coin from the BOB listed on Bithumb.
  First-day prices on the venue match the perp for all but three events (BOB, old BTT, SHIB). Dropping them changes nothing.
- Gap to the lab: 2025 is +70% with a hedge basket bought and held, +48.4% with the lab's hourly rebalanced index (daily correlation 0.96).
- **Fault: coins Upbit later delisted are missing.** Public notices name 11 with a Binance perp; 7 pass the filters. Six of the 7 made money
  after 7 days, RVN hit its stop (-31%). Adding them flips the 2025 pick from 30 days on all venues to 7 days on Upbit, and 2025 falls from
  +80% to +15%. Corrected years: 2022 +0.4, 2023 +5.8, 2024 +4.0, 2025 +14.7, 2026 +20.0. Without 2025 +7.4%, at 2x costs +6.8%.
  Entry dates for these 7 are the notice date plus two days, so they are approximate. Bithumb's delisted coins are still missing.
- So the single yearly pick is the weak part, not the trade. Averaging the 20 best earlier versions gives +13.5% a year, Sharpe 1.43,
  drawdown 8.4%, and barely moves when the coins are added (`returns_venue_fade_top20.csv`). All 128 versions make money in 2022-26.
- Harder luck check, same dates and same rule, 7 days: listings +4.2% a trade (t 3.8 by month, positive every year); random liquid coins
  -0.8%; coins with the same 3-day jump -1.9%. The listing matters, not the jump.
- Late entry: 6 h +13.7%, 24 h +14.6% a year in the rebuild, but the picks change, so read these as noise around a slower decay.
- December 2026, own check with public funding: 11 entries, +4.3% a trade (3 days), +0.7% (14 days, some still open, -4.1% without the
  best one). IOTX funding took 25% in 3 days. A live rule should skip or cap coins with extreme negative funding; this was not tested.

## IDX event book
- Built from the exchange's own daily summaries (dead names in) and the raw title feed. Unknown opens fill at the day's close.
- Own rolling choice: 2024 -5.9, 2025 +175.4, 2026 -10.9. **Without 2025: -5.8% a year** (lab: -3.5%). At 2x costs +29.0%.
  Correlation with the lab 0.90. The 2024 sign differs because the pick rests on five months of data (own pick had the market gate on).
- Unknown opens filled at the day's worst price: +38.2% against +41.1% for the fixed rule. No entry opened 19% or more up.
- Luck: 100 books of matched twins had median +5.8%, best +32.1%, against +33.0% for the accounts plan alone.
- Hindsight in picking this disclosure class: tested. Choosing the class each year on the past only, out of 52, picks a quarterly variant of
  the same title every year and gives +29.9% a year (+10.4, +138.1, -17.2).
- All 36 versions of the accounts plan are positive over 2024-26 (20% to 34% a year), but their median 2026 is -3%.
- Market exposure explains little: beta 0.33, alpha 31% a year, t 3.8. Ten trades make 76% of the summed trade return; without them the
  fixed rule falls from +41.1% to +11.4%. In 2026 the 20 accounts-plan trades averaged -11%, median -22%.

## Cascade rebound
- 2024 (+61.1) and 2025 (+3.4) match to 0.1. 2022 is -3.7 against +3.6 because one signal (13 June 2022) fires an hour earlier in the
  rebuild: -10.8% against -4.1%. One hour on one trade moves the year by 7 points.
- With the lab's exact picks: +11.2% a year, Sharpe 0.60, drawdown 32.3%. The own rolling choice (324 versions) picks the same main rule each year.
- Not luck in timing: other hours in the same weeks averaged -1.4% a trade; no draw of 5,000 beat the rule. Milder falls of 5-9% gave +0.4%.
  2020-21 has 25 more trades at +6.9% (t 4.3 by week), but those years chose the rule.
- Thin: 26 trades in 2022-26, t 2.4 by week, 1.3 without the best two. Without 2024: +4.4% a year, about cash.
- Speed and cost decide it: 1 h late +12.4%, 3 h late +4.1%; 1.5% round trip instead of 0.3% gives +7.1%. Spreads in those hours are unknown.

## Not checked
Order-book spreads and exchange outages in cascade hours; the lab's December cascade signal; Bithumb delistings; whether idx.id ever
changes a publication time afterwards; the lab's 2021-23 years of the IDX book (sleeve H alone); the 2006-19 test of sleeve H.

## Run
`load.py` first (rebuilds the 1 GB hourly panel in 20 seconds; it was deleted), then `cascade.py`, `cascade_luck.py`, `venue.py`,
`venue_cmp.py`, `venue_gap.py`, `venue_placebo.py`, `venue_dead.py`, `collide.py`, `venue_dec.py`, `idx.py`, `idx_roll.py`, `idx_cmp.py`.
