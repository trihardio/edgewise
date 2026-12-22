# Round 17, IDX lab: report (2026-12-22)

## Verdict
A ranked weekly book of the strongest stocks (IDX Leaders Book v1) made money in years it was not built on: +14.7% a year in
2020-2026 after costs, worst fall 16%, while holding the same stocks lost 0.8% a year and IHSG lost 2.7%. It met six of the
seven pass items frozen beforehand and **missed the seventh, so by its own rule it fails**: v10 replayed on the same tier made
35.0% a year (Sharpe 1.82). The ledger says v10 was tuned on 2018-2026, so those are its own training years; I knew that when
I wrote the item, so the item stands. On 2005-2019 the book beat v10 clearly (22.9% against 9.3%).

The gain is lumpy. 2021 (+38%) and 2025 (+77%) carry it: without those two years it makes 1.0% a year. 15 of 285 names hold
92% of the gain; without them the average trade is about zero.

## Edge map (design 2005-2019, bought a session late; a round trip costs about 1.4%)
- 1 and 5 sessions: no fact beats the tier by more than 0.7% (5bn+ tier: 0.5%). Nothing to build.
- 20 sessions, 5bn+ tier: volume pickup +1.0% in both halves (t 3.8 / 2.9), 1-month momentum +0.9%, 3-month +1.1%.
- 60 sessions: 3-month momentum +2.7% / +3.0%; 12-month gain per unit of risk +2.1% / +2.8%; the ten best names by the
  six-part mix +4.5% / +4.7% in the 1bn+ tier. That excess exists only in a bull-labelled market (+6.6% against -0.6%).
- Low volatility ranks well (IC -0.06 to -0.09) but adds no mean return. Losers keep losing: no reversal to buy.
- The tier itself earned 38-45% a year (arithmetic) with breadth above 50% and 1-7% below.

## Route tree
A Leaders book: frozen, read once. B Low volatility: dead, lowered odd Sharpe (1.63 against 1.68). C ARA/ARB closes: stopped. Three of 20
cells were positive in both halves, so my kill rule did not strictly fire: 3 sessions after a first ARA close (+1.4% / +0.7% net, t 0.8 /
0.4, median trade -3.6%) and 5 after an ARB close (+1.0% / +2.0%) or a first ARB close (+1.3% / +0.1%), both negative in the clean-open years. Neither clears twice the cost in both halves. D Commodity trend (World Bank monthly prices): dead, t 0.42 pooled. E Timing the
whole tier: dead alone (Sharpe 0.54 / 0.31 gated, 0.68 / 0.52 held), kept as a half-size switch in A. F Calendar: dead, about 1.0%
over the four best days, under one round trip. G v10 with 2% risk: dead, Sharpe not higher. Kill rules: ROUTES.md.

## The frozen rule (FREEZE.md has the exact text and code hash)
Stocks trading Rp 1 bn a day or more. Rank by the average of six percentile ranks: 3-month return, 12-month return over volatility,
nearness to the year high, volume pickup, market-neutral 12-month momentum, dividend yield. Once a week, buy the best at the next
open until 10 are held, at most 3 per industry. Sell when the rank falls below 25 or the close is 4 ATR under the highest close
since entry. Stake 1% risk, at most 10% of equity, half when no more than 50% of stocks are above their 50-day average.

| | Design odd | Design even (check) | Design all 2005-19 | Sealed 2020-26 | Sealed, 2x costs |
|---|---|---|---|---|---|
| CAGR | 23.6% | 22.3% | 22.9% | **14.7%** | 8.9% |
| Sharpe | 1.75 | 1.73 | 1.74 | **1.29** | 0.82 |
| Max drawdown | -21.8% | -14.7% | -20.9% | **-16.0%** | -19.6% |
| Trades a year | | | 64 | 96 | 96 |
| Mean a trade | | | +6.7% / +0.46R | +3.2% / +0.19R | +1.8% |
| Win rate (break-even) | | | 45.1% (26.7%) | 37.2% (29.6%) | 34.6% (30.5%) |
| Profit factor | | | 2.55 | 1.63 | 1.36 |

Same dates, 1x costs:

| CAGR / Sharpe / drawdown | Design 2005-19 | Sealed 2020-26 |
|---|---|---|
| Hold the 1bn+ tier | 11.6% / 0.60 / -64.8% | -0.8% / 0.07 / -45.4% |
| Hold the 5bn+ tier | 13.4% / 0.63 / -68.8% | -6.3% / -0.16 / -51.2% |
| IHSG (price only) | 13.1% / 0.71 / -60.7% | -2.7% / -0.05 / -46.3% |
| v10, 5bn+ | 5.9% / 0.58 / -25.0% | 14.4% / 0.94 / -25.6% |
| v10, 1bn+ | 9.3% / 0.80 / -27.0% | 35.0% / 1.82 / -21.8% |
| Random books, 95th percentile CAGR | 7.1% (200 books) | 3.0% (100 books; best 6.0%) |

Sealed by year: 2020 -0.2, 2021 +38.0, 2022 -0.3, 2023 -0.1, 2024 +13.6, 2025 +77.4, 2026 -6.9.
FREEZE.md quotes 6.7% for the random books' design 95th percentile; that came from a 3-book dry run, 7.1% is the 200-book figure.
Design by year: +15, +48, +60, -16, +25, +49, +26, +41, -3, +7, -5, +42, +24, +48, +15 (2005 to 2019).

Pass items: 1 beats holding and IHSG by 5 points, yes. 2 Sharpe at least 0.87, yes. 3 drawdown within 25%, yes. 4 trades, PF, 2x costs,
yes. 5 beats random books, yes. **6 beats v10 on both tiers, no** (yes on 5bn+, narrowly on CAGR; no on 1bn+). 7 both halves
positive, yes (11.1% and 17.7%).

## Checks
- Causality: 20 random decision days recomputed on cut data, 0 mismatches.
- Data source: on the exchange's own daily summaries from 2022-12, delisted stocks included, 11.8% a year, Sharpe 1.08. Same panel with
  today's list only 13.6%; Yahoo over those dates 17.0%. So expect the live figure nearer 12% than 15%.
- Without the best 10 days: 9.8% a year. Without 2025: 6.5%.
- Design neighbours (slots 8-12, keep 20-35, trail 3-6 ATR, risk 0.75-1.5%): Sharpe 1.49 to 1.88. Older scores decay in order: 5
  sessions late 1.48, 20 late 1.22, 60 late 0.95. A random third of names removed: median 16.5% a year, worst of 60 draws 12.0%.
- `config/risk.yaml`: the rule obeys 1% a trade, 20% a position, 3 per cluster (Yahoo industry as the cluster). It does not obey the
  5% total open-risk cap (ten names can reach 10%). With that cap: design 15.3% / 1.63, sealed 7.9% / 0.96 / -12.9% (run after the
  read, description only).
- Half v10, half this book: design 15.9% / 1.45, worse than this book alone (22.9% / 1.74). Correlation 0.50.

## Versions
106 book versions logged before the freeze (`versions.csv`), one run after the read. Not in that file: 208 map cells, composite
and timing tables, 20 ARA/ARB cells, 28 commodity cells, 6 v10 cells, stale-score and cost reruns. Design deflated Sharpe against 106
versions: 0.9999, flattering because the map had already seen both design halves. The sealed read is the evidence.

## Limits
- Older rounds read 2020-26 for other rules, and the breadth switch leans on their lesson. The window is now spent for this rule.
- Design years lack delisted stocks, and most Yahoo opens before 2015 copy the close. Fills there are in effect a session late; buying
  at the next close gives the same result (22.6% against 22.9%).
- Not tested: rights issues and index rebalances (no free dated source on disk), Lebaran, US/Asian overnight lead (closed in round 8),
  hourly entry timing, broker fills. ARA/ARB used daily bars only. v10 is my replay, not the app's engine.
- Dividend yield and industry must be available live. The YAML rules cannot rank stocks, so the bot needs its own module.

## Suggestion to the lead
Do not call it passed. It is a reasonable unpassed paper test beside v10, not a replacement. The bot's 0.25% paper risk would hold a
quarter of the tested stakes, so judge it in R or run it on its own paper account. Breadth was 0.19 on 2026-12-11: it would start at half size.

## Files
All in `scripts/research/round17/idx/`: ROUTES.md, FREEZE.md, versions.csv, lib.py, book.py, rule.py, v10.py, sealed.py, post.py,
edge_map.py, map2.py, map3.py, a1-a8 (route A, B), c1.py, d0_fetch.py, d1.py, out/sealed.json, out/sealed_trades.parquet, out/edge_map.csv.
