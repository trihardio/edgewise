# Round 18, IDX core lab: report (2026-12-22)

## Verdict
**No layer passes.** Two were frozen on 2005-2019 and read once on 2020-2026. Both improved 52w v10 in the design years and both made it worse in the
sealed years: yearly return 35.0% fell to 25.2% (F1) and 28.8% (F2), Sharpe 1.82 to 1.59 and 1.49. v10, Alt v4 and Calm v5 stay as they are.

Two findings are worth keeping, neither a pass:
1. **The 1R target is reachable on a small part of the signals.** v10 signals in the top tenth by residual momentum averaged **+1.09R in design
   (66 trades) and +1.37R in 2020-26 (69 trades, 10 a year)**. Alt v4: +0.66R and +2.22R. Calm v5 did not hold: +1.19R, then +0.26R. This reading
   was announced in FREEZE.md. It has under 100 trades and rests on few big winners.
2. **The 5% open-risk cap costs return because it limits exposure.** Counting risk to the trailing line instead of the first stop gave v10 35.6% a year
   against 19.5%, but a plain first-stop cap near 10.6% gives 32.3% with the same money invested. Description, not a pass; see the follow-up section.

Cutting when breadth breaks, the idea for 2022, 2024 and 2026, loses money on all three rules in both periods.

## Design beside sealed (stocks trading Rp 1 bn a day or more, Rp 100 m, 1% risk, median of 15 same-day orders)
F1 = size 0.25% to 1% by residual momentum, plus sell half of everything after an IHSG shock (-3% in a day or -5% in five).
F2 = F1 plus one second unit at +2R once the trailing line is above the entry price.

| | v10 | F1 | F2 | Alt v4 | F1 | F2 | Calm v5 | F1 | F2 |
|---|---|---|---|---|---|---|---|---|---|
| Design, a year | 9.3% | 10.4% | 12.2% | 8.3% | 8.0% | 9.5% | 13.3% | 12.1% | 12.8% |
| Design Sharpe | 0.80 | 1.03 | 1.04 | 0.68 | 0.80 | 0.84 | 0.99 | 1.14 | 1.06 |
| Design drawdown | 27.0% | 20.2% | 21.3% | 32.0% | 22.7% | 23.5% | 20.4% | 13.6% | 16.0% |
| **Sealed, a year** | **35.0%** | **25.2%** | **28.8%** | 25.1% | 24.6% | 24.5% | 29.2% | 25.0% | 31.1% |
| **Sealed Sharpe** | **1.82** | **1.59** | **1.49** | 1.43 | 1.54 | 1.32 | 1.52 | 1.55 | 1.61 |
| **Sealed drawdown** | **21.8%** | **20.8%** | **22.6%** | 23.9% | 21.2% | 21.8% | 23.0% | 17.4% | 20.5% |
| Sealed at 2x costs, a year | 27.9% | 20.1% | 23.3% | 20.5% | 20.2% | 19.6% | 23.6% | 20.4% | 26.7% |
| Sealed mean R (target 1R) | 0.74 | 0.64 | 0.84 | 0.83 | 0.79 | 0.89 | 0.85 | 0.76 | 1.04 |
| Sealed trades a year | 48 | 53 | 48 | 35 | 41 | 37 | 41 | 45 | 43 |
| Sealed total R a year | 33.8 | 25.2 | 29.5 | 25.5 | 25.0 | 25.1 | 33.9 | 28.1 | 35.7 |
| Sealed win rate | 37.7% | 37.2% | 31.9% | 38.0% | 38.3% | 31.9% | 25.7% | 24.9% | 22.7% |

In F2 a trade's R is the profit of both units over the first unit's risk. Total R counts 1% of equity as 1R.

v10 by year, 2020 to 2026: plain +8, +164, +14, -1, +20, +95, +8. F1 +9, +113, -3, 0, +13, +91, -3. F2 +9, +128, -2, +1, +16, +118, -6.

**Pass items (v10):** 1 better Sharpe or drawdown: F1 no, F2 no. 2 Sharpe, drawdown and 2x costs: yes, yes. 3 five of seven years positive: F1 no (4), F2 yes.
4 positive without the best 10 days: yes (17.0%, 17.9%). 5 helps another parent: yes, yes. 6 beats 95% of shuffled sizes: **no** (1.59 against 1.72), it did in design.
7 exchange data with delisted stocks from 2022-12: yes (Sharpe 1.24 to 1.29 and 1.27).

**Why it failed.** The sizer puts less on v10's weaker half. In design that half lost 0.07R a trade; in 2020-26 it made +0.58R, so cutting it cost money.
Those are the years v10 was tuned on, where nearly everything it bought worked, so this window is a hard test for any layer that reduces size.
F1 lowered drawdown in all 12 parent, tier and data-source cells and raised Sharpe in 11; v10 at 1 bn, the frozen test, is the one it missed. Those cells
overlap heavily, so they are not 12 tests. It is a drawdown tool that costs return, not an improvement.

## The 1R target: mean R by residual momentum, one trade per signal
Residual momentum = the stock's return over about a year, skipping the last month, after removing its IHSG beta, divided by its volatility. The percentile is
against the same rule's earlier signals. Design is 2005-19, sealed 2020-26 (out/post_q.csv, d1_resq.csv).

| Percentile | v10 design / sealed | Alt v4 design / sealed | Calm v5 design / sealed |
|---|---|---|---|
| All signals | +0.27 / +0.71 | +0.19 / +0.71 | +0.38 / +0.57 |
| Lower half | -0.07 / +0.58 | -0.12 / +0.24 | +0.15 / +0.32 |
| 50 to 80 | +0.33 / +0.29 | +0.26 / +0.35 | +0.55 / +0.43 |
| 80 to 90 | +0.32 / +1.33 | +0.57 / +0.80 | +0.19 / +1.55 |
| **Top tenth** | **+1.09 / +1.37** | **+0.66 / +2.22** | +1.19 / +0.26 |

Top tenth, sealed:
- v10: 10 trades a year, 13.7R a year, wins 50.7% (break-even 20.7%), +1.25R at 2x costs, +0.56R without its best five trades, +0.74R without 2021 and 2025.
- Alt: 7.7 a year, 17.1R a year, wins 50.9%, +2.08R at 2x, +0.95R without its best five, +1.58R without 2021 and 2025.
- Against random same-year signals of the same rule: v10 p = 0.002 in design and 0.05 sealed; Alt 0.11 and 0.001.
- 38 of Alt's 53 trades are the same stock and day as v10's, so this is close to one result, not two.
- An account taking only these made 4.6% a year in design and 13.2% sealed on v10, against 9.3% and 35.0% for all signals. **It raises R, not profit.**
- Exchange data with delisted stocks from 2022-12: v10 +2.08R on 32 trades, Alt +2.66R on 24, but only +0.37R and +0.35R without the best five.

## What each route showed (design; sealed where stated)
| Route | Result |
|---|---|
| Size by market state (breadth, index trend, index volatility, rupiah) | dead: signs differ between odd and even quarters |
| Size by stock volatility, liquidity rank | not better; halving high-ATR signals lowers v10's Sharpe to 0.74 |
| Meta-model sizer (ridge on 11 facts, refitted yearly) | dead: v10 0.86, Alt 0.62 (from 0.68), Calm 0.98 (from 0.99) |
| Residual-momentum sizer | best sizer; beat all 100 shuffles on every parent in design, failed sealed |
| Pyramid alone at +2R | more return, no better Sharpe. Sealed v10: 34.4%, Sharpe 1.55, drawdown 29.6%, mean R 0.89 (from 0.74) |
| Which signal first when cash is short | nothing: combined momentum rank and meta-model rank both move Sharpe by 0.02 or less |
| Scale by the account's own volatility | v10 +0.04 at most, Alt -0.02 to +0.01 |
| Breadth cut (half or all, breadth under 50% or 40%) | hurts every rule. Sealed, half under 40%: v10 26.2%, Alt 19.8%, Calm 21.5%. After such a break the held trades still gained +4% to +5% on average to their own exits |
| IHSG shock, sell half | design Sharpe +0.07, +0.01, +0.10; sealed alone -0.12, +0.06, +0.07. Not adopted |
| IHSG or rupiah shock, block entries | wrong way round: signals within 20 sessions after an IHSG -5% week made +0.89R / +0.68R, against +0.39R / +0.11R otherwise |
| Stock's own lower-limit day while held | under 11 cases, no result. A 5% fall on 3x value is the only event followed by losses in both halves (-1.7% / -5.5%, 84 cases) but adds only 0.05 to 0.08 Sharpe on two rules and nothing on v10 |
| 5% open-risk cap, first stop against trailing line | design 6.8 to 9.0%, 6.2 to 8.2%, 10.2 to 13.3% a year; sealed 19.0 to 35.6%, 17.2 to 20.4%, 18.2 to 29.1% (v10, Alt, Calm) |

## Checks
- The simulator reproduces round 17's v10 to the last digit in design, and its sealed 35.0%, 1.82 and 21.8%.
- No lookahead: signals, sizes, shock flags and trailing lines recomputed on cut data at 12 dates, 36 cells, 0 mismatches.
- Design t of the layer's monthly gain over v10 is 2.3, below about 3 for the best of 40 tries. Sealed it is -1.2 (F1) and -1.9 (F2). I should have weighed that more before the freeze.
- 40 layers on three parents in versions.csv. Not in it: 81 map rows (26 signal states, 19 events, 36 pyramid triggers), 45 blocking rows, 60 percentile cells, the control shuffles.
  FREEZE.md says 42 layers; the right count is 40.
- Ten names hold 86% of v10's sealed gain, 96% of Alt's and all of Calm's.

## Limits
- 2020-26 is the parents' tuning window, so their level there is flattering; on the exchange's data from 2022-12 v10 made 20.0% a year, Sharpe 1.24, drawdown 27.0%.
- The top-tenth checks in post2.py (same-year draws, account, exchange data) were run after the read and only describe. The band table itself was announced.
- Design years lack delisted stocks and most opens before 2015 copy the close. Half sales are not rounded to 100-share lots.
- The 60% IDX bucket, the 15% drawdown halt and the daily loss limit are not modelled. The trailing line is a closing rule, so a gap can lose more than the cap counts.
- UMA and suspension notices were not tested here. The idx_new lab is probing the exchange's dated UMA list.

## Follow-up: how the 5% open-risk cap is counted (description, not a pass)
Asked by the lead after the sealed read. No new variant, no size, cut or pyramid layer. **The gain is more exposure, not a better rule.** Counting to the trailing
line gives about the same result as counting to the first stop with a cap of 8% to 11%, and in practice it nearly removes the cap: money invested reaches 100%.

**How risk is counted.** Shares x (entry price - line), **floored at zero**. The line is the higher of the first stop and the trailing line at the last close; for Calm
v5 it is the 50-day average. A position at or above break-even counts zero and never frees room for others. Break-even here ignores costs, about 1.4% a round trip.

Yearly return % at 1x / 2x costs; Sharpe 1x / 2x; drawdown % 1x / 2x, marked at each close; then yearly return without that run's own ten best names (rerun).
| | Cap counted to | 2005-19 | 2020-26 | Exchange data, 2022-12 on |
|---|---|---|---|---|
| v10 | first stop, 5% | 6.8 / 3.1; 0.72 / 0.35; 21.3 / 28.9; 0.8 | 19.5 / 15.6; 1.49 / 1.24; 17.9 / 19.1; 4.5 | 10.8 / 8.7; 0.98 / 0.80; 16.7 / 17.6; -5.6 |
| v10 | trailing line, 5% | 9.0 / 4.2; 0.77 / 0.40; 25.6 / 31.9; 2.2 | 35.6 / 29.3; 1.88 / 1.60; 23.4 / 24.6; 12.7 | 20.8 / 17.2; 1.35 / 1.11; 20.6 / 22.6; -2.3 |
| v10 | first stop, matched (8.7 / 10.6 / 10.2%) | 8.9 / 4.1; 0.76 / 0.39; 27.0 / 33.1 | 32.3 / 26.0; 1.76 / 1.47; 21.1 / 23.3 | 20.2 / 16.2; 1.30 / 1.05; 23.1 / 24.6 |
| Alt v4 | first stop, 5% | 6.2 / 3.2; 0.64 / 0.36; 25.8 / 35.5; 2.4 | 17.2 / 14.2; 1.36 / 1.18; 16.3 / 16.8; 2.5 | 8.7 / 6.6; 0.86 / 0.66; 15.1 / 16.6; -5.2 |
| Alt v4 | trailing line, 5% | 8.2 / 4.1; 0.69 / 0.39; 27.5 / 36.1; 2.9 | 20.4 / 15.8; 1.37 / 1.09; 20.7 / 21.9; 3.4 | 12.6 / 9.1; 0.98 / 0.75; 21.8 / 23.6; -10.0 |
| Alt v4 | first stop, matched (7.8 / 7.6 / 8.2%) | 8.2 / 4.3; 0.69 / 0.40; 29.0 / 38.7 | 22.1 / 18.1; 1.44 / 1.24; 18.5 / 19.2 | 12.0 / 8.8; 0.93 / 0.71; 21.2 / 22.5 |
| Calm v5 | first stop, 5% | 10.2 / 6.3; 0.92 / 0.60; 17.4 / 22.9; 5.6 | 19.3 / 15.5; 1.24 / 1.06; 17.1 / 18.1; 1.7 | 7.2 / 4.6; 0.70 / 0.47; 17.6 / 18.6; -4.0 |
| Calm v5 | trailing line, 5% | 13.3 / 8.2; 0.99 / 0.65; 20.4 / 25.6; 7.2 | 29.1 / 23.6; 1.51 / 1.26; 23.0 / 24.1; 1.1 | 9.7 / 6.3; 0.75 / 0.51; 23.2 / 24.4; -3.1 |
| Calm v5 | first stop, matched (none / 10.4 / 10.2%) | 13.3 / 8.1; 0.99 / 0.65; 20.4 / 25.6 | 29.0 / 23.5; 1.51 / 1.26; 23.0 / 24.1 | 9.7 / 6.3; 0.75 / 0.51; 23.2 / 24.4 |
| v10 + Alt | first stop, 5% | 5.6 / 1.7; 0.57 / 0.21; 25.1 / 37.2; 0.7 | 16.0 / 12.1; 1.33 / 1.04; 13.8 / 16.1; 2.8 | 8.9 / 6.4; 0.86 / 0.62; 17.3 / 18.7; -5.6 |
| v10 + Alt | trailing line, 5% | 7.7 / 2.9; 0.64 / 0.28; 29.7 / 41.3; 2.3 | 24.0 / 18.6; 1.44 / 1.15; 20.3 / 22.5; 7.8 | 16.0 / 11.7; 1.05 / 0.79; 24.5 / 26.3; -4.2 |
| v10 + Alt | first stop, matched (8.4 / 9.3 / 9.3%) | 7.3 / 2.5; 0.60 / 0.25; 31.2 / 42.0 | 23.6 / 17.8; 1.36 / 1.07; 22.9 / 25.1 | 11.9 / 8.1; 0.88 / 0.62; 25.6 / 26.9 |

Positions open, average / highest; % of equity invested, average / highest; worst 1-day loss %; worst 5-day loss %; loss % in the two-day lower-limit stress.
| | Cap counted to | 2005-19 | 2020-26 | Exchange data, 2022-12 on |
|---|---|---|---|---|
| v10 | first stop, 5% | 3.4 / 16; 30 / 93; 6.0; 8.6; 44 | 4.0 / 18; 22 / 75; 5.2; 11.7; 29 | 2.8 / 19; 16 / 71; 5.2; 11.4; 29 |
| v10 | trailing line, 5% | 3.5 / 13; 38 / 100; 6.8; 9.4; 51 | 4.6 / 20; 35 / 100; 8.0; 18.4; 43 | 2.9 / 20; 23 / 100; 7.0; 14.6; 44 |
| v10 | first stop, matched | 3.5 / 13; 38 / 100; 6.8; 9.4; 51 | 4.5 / 20; 36 / 100; 7.7; 16.1; 43 | 3.0 / 22; 23 / 100; 7.5; 16.4; 44 |
| Alt v4 | first stop, 5% | 3.6 / 14; 30 / 100; 4.6; 9.5; 44 | 4.0 / 17; 26 / 87; 3.8; 8.7; 37 | 2.9 / 18; 20 / 80; 4.2; 9.3; 35 |
| Alt v4 | trailing line, 5% | 3.7 / 14; 38 / 100; 6.0; 12.7; 51 | 4.2 / 19; 36 / 100; 5.2; 11.9; 44 | 2.9 / 17; 26 / 100; 5.7; 13.9; 44 |
| Alt v4 | first stop, matched | 3.7 / 15; 39 / 100; 6.0; 12.7; 51 | 4.2 / 19; 35 / 100; 4.6; 11.4; 44 | 3.0 / 19; 25 / 100; 6.2; 15.5; 44 |
| Calm v5 | first stop, 5% | 4.0 / 15; 35 / 98; 6.4; 9.5; 48 | 3.6 / 15; 28 / 100; 5.5; 10.7; 38 | 2.7 / 15; 21 / 75; 5.3; 10.5; 34 |
| Calm v5 | trailing line, 5% | 4.0 / 16; 44 / 100; 6.6; 12.0; 51 | 3.9 / 16; 38 / 100; 6.7; 16.1; 47 | 2.8 / 16; 28 / 100; 6.3; 15.7; 45 |
| Calm v5 | first stop, matched | 4.0 / 16; 44 / 100; 6.6; 12.0; 51 | 3.9 / 18; 38 / 100; 6.7; 16.2; 47 | 2.8 / 16; 28 / 100; 6.3; 15.7; 45 |
| v10 + Alt | first stop, 5% | 4.2 / 17; 33 / 95; 4.8; 9.1; 44 | 4.7 / 20; 26 / 77; 4.1; 8.0; 32 | 3.3 / 20; 19 / 71; 4.2; 9.0; 31 |
| v10 + Alt | trailing line, 5% | 4.3 / 16; 43 / 100; 7.0; 11.7; 51 | 5.4 / 22; 39 / 100; 6.1; 14.8; 42 | 3.5 / 22; 27 / 100; 6.1; 15.9; 44 |
| v10 + Alt | first stop, matched | 4.3 / 15; 44 / 100; 7.0; 11.7; 51 | 5.3 / 23; 40 / 100; 6.7; 15.2; 42 | 3.7 / 23; 27 / 100; 6.8; 15.8; 44 |

By year, 2020-26, % (1x costs). Design and exchange years are in out/heat_years_design.csv and out/heat_years_official.csv.
| | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| v10, first stop, 5% | +7 | +73 | +12 | -1 | +12 | +64 | -9 |
| v10, trailing line, 5% | +9 | +161 | +12 | -1 | +20 | +108 | +7 |
| Alt v4, first stop, 5% | +8 | +70 | +32 | -7 | +11 | +29 | -1 |
| Alt v4, trailing line, 5% | +7 | +80 | +18 | -4 | +10 | +43 | -1 |
| Calm v5, first stop, 5% | +13 | +44 | +43 | +1 | +15 | +36 | -8 |
| Calm v5, trailing line, 5% | +12 | +97 | +66 | -2 | +15 | +56 | -10 |
| v10 + Alt, first stop, 5% | +2 | +74 | +17 | -7 | +16 | +36 | -4 |
| v10 + Alt, trailing line, 5% | +6 | +118 | +11 | -5 | +15 | +66 | +1 |

- **Matched exposure.** Same average money invested: Alt and Calm do no better in 2020-26 (20.4% against 22.1%, 29.1% against 29.0%). v10 makes 35.6% against 32.3%, but only 9.0% against 8.9%
  in design and 20.8% against 20.2% on exchange data. Sharpe differs by 0.12 at most at 1x, apart from v10 + Alt on exchange data (1.05 against 0.88, four years only).
- **Gap risk.** In 2020-26 the worst five days cost v10 18.4% against 11.7%; the worst of the 15 orders lost 20.9%. The stress takes the worst day of each run: every holding opens at
  the lower limit in force that day, twice in a row. It costs 42% to 51% of equity with the trailing count and 29% to 48% with the first stop. **Neither count protects against it:
  a "5%" cap can lose 29% or more.** At the 7% limit in force since 2026-10-19 a fully invested account would lose 13.5%.
- With the trailing count, risk to the first stops reached 9.5% to 12.2% of equity, about double the stated 5%.
- Without the ten best names most of the profit goes under both counts, and on exchange data both lose money on every rule. The count does not fix the concentration.
- Calm's matched cap in design is "none": with no cap at all, exposure was the same as with the trailing count.
- Medians of 15 same-day orders (the route table above used nine, hence 19.0% there and 19.5% here). Matched caps were set on 5 orders to within about half a point of exposure.
  Holdings that stop trading stay at their last price. Script heat.py matches lib18's account exactly; results in out/heat_*.csv.

## Suggestion to the lead
Change no rule. Show the residual-momentum percentile as a label on v10 and Alt setups, and let the paper test record R by band: that is the only clean evidence left
for the 1R claim. Do not present the trailing count of the 5% cap as an improvement: it is a looser cap. If Rassam wants more
exposure, ask him for a higher number on the first-stop count, which says plainly what is at risk.

## Files
ROUTES.md, FREEZE.md, versions.csv, lib18.py, layers.py, sealed.py, t0.py, map1-3.py, a1.py, a2.py, c1.py, d1.py, causal.py, post.py, post2.py, heat.py; out/sealed.json,
out/official.json, out/a1.csv, out/a2.csv, out/map*.csv, out/c1.txt, out/post.txt, out/post_q.csv, out/post2.txt.
