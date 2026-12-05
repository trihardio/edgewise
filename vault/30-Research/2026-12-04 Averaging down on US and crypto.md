---
type: research
status: draft
market: us, crypto
tags: [research, us, crypto, execution, drawdown, sizing]
source: claude
updated: 2026-12-04
---
# Averaging down on US stocks and crypto (2026-12-04)
The IDX study ([[2026-12-04 Averaging down on IDX]]) run again on two other markets, same design and policies, rules
fixed before the run, one pass. Markets move differently ([[Averaging Down]] is judged per market). Run by a subagent;
headline rows re-read from the output files on 2026-12-04 and matched its report.
Code: `scripts/research/us_avgdown_study.py` (the shared engine) and `crypto_avgdown_study.py`.
Output: `data/results/us_avgdown_study.txt` / `.json`, `data/results/crypto_avgdown_study.txt` / `.json` (HEADLINE
block at the top).

## Verdict
- **US: no usable answer.** On today's Nasdaq-100 every add looks good (blind add +32.4% mean over 120 sessions in
  2018+, +10.6 points over the same-day market). The list holds only the companies that survived and grew into the
  index, which is exactly the bias that makes buying a fall look clever. Nothing here can be used until the test runs
  on the index as it was on each date, dead names included.
- **Crypto: no add rule has an edge.** After a 40% fall (point-in-time top 40, delisted coins in), the added coins
  trailed the same-day market in both periods, blind or on a reclaim. Holding, cutting and adding all lost 31-46% of
  the first stake on average.
- **Healthy breadth was the worst case to add in, on crypto as on IDX** (blind add -21.0% when 40% or more of the
  list was above its 50-day average, against +7.2% under 20%).
- **The 10% stop did not rescue adds on crypto** (whole position -39% to -42% with it).

## US (Nasdaq-100 today, 101 names, 2009-2026)
30% fall from the 60-session high, 120 sessions, costs 0.05% a side, closes-only fills (as on IDX).

| Added shares, mean / median / % positive / vs same-day market | 2018+ (355 events) | 2009-17 (115 events) |
|---|---|---|
| ADD blind | +32.4 / +21.6 / 71% / +10.6 | +17.9 / +14.8 / 68% / +2.5 |
| ADD R1 (reclaim) | +26.9 / +14.8 / 70% / +8.4 | +13.3 / +12.0 / 73% / +1.7 |
| ADD R4 (reclaim, volume, breadth) | +19.9 / +7.3 / 60% / +9.5 (48) | +21.3 / +18.7 / 73% / +10.1 (22) |
| Same names, random liquid days | +21.8 / +9.5 / 62% | +15.1 / +11.9 / 66% |

Whole position: hold -9.1% (2018+) and -19.2% (2009-17); blind add +7.1% and -10.2%; cut -31.4% in both.
Reclaim minus blind: -5.6 points (90% interval -8.4 to -2.5) in 2018+ and -4.7 (-7.0 to -2.2) in 2009-17: waiting
for the reclaim cost money on these survivors, because they all went back up.

## Crypto (point-in-time top 40, Binance spot, 2017-2026)
360 coins ever in the list, 91 whose bars end early (delisted), all kept. 40% fall, 120 days, costs 0.1% a side.

| Added coins, mean / median / % positive / vs same-day market | 2023+ (377 events) | 2017-22 (406 events) |
|---|---|---|
| ADD blind | -1.9 / -21.3 / 31% / -1.5 | +9.1 / -16.9 / 34% / -4.0 |
| ADD R1 (reclaim) | -4.6 / -22.5 / 32% / -1.2 | +11.9 / -14.1 / 36% / -2.4 |
| ADD R2 (+ volume) | -13.9 / -24.1 / 29% / -9.4 | +10.5 / -15.5 / 35% / -8.5 |
| ADD R4 (all three) | -21.8 / -32.5 / 27% / -16.8 | +27.8 / -36.0 / 23% / -1.9 |
| Same coins, random liquid days | +0.4 / -28.4 / 31% | +41.2 / -19.3 / 37% |

- Whole position: hold -43.7% (2023+) and -37.3% (2017-22); blind add -44.7% and -32.8%; cut -42.6% and -42.5%.
- Reclaim minus blind: -2.7 (-5.4 to 0.0) in 2023+, +2.8 (-3.1 to 8.3) in 2017-22. Cannot tell.
- Coins whose data stops inside the horizon valued at zero instead of their last close (21 events): blind add -4.7% in
  2023+; the reclaim difference barely moves.
- The mean is lifted by a few coins that multiplied; the median added coin lost 14-36%.

## Checks
Every add fills after its trigger (asserted); 300 triggers and 300 events per fall size rebuilt from bars cut at the
trigger date, breadth included; all passed. Flat and zero-volume bars: at most 0.011% (US) and 0.03% (crypto) of the
days the study acts on.

## Limits
- US: survivor-only list (above). 18 names have no bars before 2018. Real opens not used.
- Crypto: spot longs only; no perps, funding or leverage. The first year's lists hold 0-16 coins. N counts calendar days.
- Neither tests a cancel on a chart level, more than one add, or flow.

Related: [[Averaging Down]] · [[2026-12-04 Averaging down on IDX]] · [[Market Breadth]]
