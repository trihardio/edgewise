# Sleeves lab: routes and kill rules (written 2026-12-22, before any run)

Design to 2023-12-31, chosen on odd quarters, checked on even. Sealed 2024-01-01 to 2026-11-30, one look a finalist.
Every loader cuts at the seal unless called by the one sealed script. Costs as the brief. Cost of an edge-map pair =
turnover x side cost, both legs, one full rebalance = about 0.24% x share of names replaced x 2 legs.

| # | Route | Who loses on the other side | New because | Kill |
|---|---|---|---|---|
| A | Trend sleeve: volatility-targeted long/short or long/flat on majors, daily | Holders who sell winners early; forced sellers late in a fall | Portfolio form with shorts and vol target; but Table C says the daily trend family read 2017-2026 | Design only. No sealed look: spent. Recommendation to paper at most |
| B | Positioning facts (open interest change, open interest over volume, retail and top-trader ratios) held 3-14 days | The crowded leveraged side | Round 11 ran weekly baskets and a decile form; new use = members of a blend, orthogonal to flow and funding | Pair spread under 2x cost, or sign flips odd/even |
| C | Spot against perp: spot taker share, spot share of volume, premium over index | Perp speculators, against holders who pay in full | Never run (recall: nothing) | as B |
| D | Shape of the day from 1h bars: session returns, skew, absorption (buying share in falling hours), impact, lag to BTC | Impatient flow at fixed hours | Hourly holds failed on cost; daily holds of these facts never run | as B |
| E | Residual momentum with skip, several windows, as a blend member | Slow reaction to coin news | S3's 2024-07+ never read; only as a member | as B |
| F | Supply: tokens released in the last and next 30 days over supply in circulation | Holders of a growing supply | Cliffs were event shorts; the daily rank is new. Schedules are as known today, a lookahead risk | as B, or fewer than 25 coins a day |
| G | Book depth | - | Not run: 2023 on gives one design year, and 80 coins to 2026 is over the 4 GB limit | - |

A sleeve is worth a freeze only if its design correlation with the Flow Book is under 0.4 and it adds in months when alts rose.
At most 60 versions, all in versions.csv. Edge-map cells are facts, not versions; their number is reported.

## Notes added during the work (2026-12-22)
- From the web lab (`../web/report.md`), passed on by the lead: the CTREND factor is not built here, because a re-audit
  (arXiv 2611.01951) takes its Sharpe from 2.08 to 0.01. `bookDepth` starts in 2023, so a depth fact has one design year
  and cannot carry a finalist alone: route G stays closed. `metrics` files reach 2021-12 to 2026-12-20.
- After the edge map (`out/edge_map_top80.csv`, `out/edge_map_top40.csv`), blends use only facts whose pair has a
  correlation with the Flow Book under 0.3 and the same sign in odd and even quarters. Signs come from the map, so the
  design figures of the blends flatter them.
