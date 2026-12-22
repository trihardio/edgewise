# Flow Book lab, round 19 (2026-12-22)

**Verdict: WIN.** The book got clearly stronger. A machine that each 1 January chooses facts, signs and risk layer from earlier days
only made **+31.8% a year at 1x, Sharpe 1.87, drawdown 14.7%** (2022 to November 2026, every year up). The live book made
+22.0%, 1.31 and 14.6% over the same days. At 2x leverage, expect roughly double the return and a 20 to 30% drawdown.

## What changed
1. **Buying over four horizons** (3, 7, 14, 28 days) instead of 7 days only. Largest single gain: 7-day flow alone 1.49, four horizons 1.66.
2. **Buying measured against open interest**, funding over 1 to 14 days, and fading the retail crowd (long/short ratio, open interest growth).
3. **No cell picked.** v2 is the average of 126 versions (7 fact sets, top 40/80/150, best 10/20/30%, holds of 5 to 20 days).
   All 126 made money in 2022-26 (Sharpe 1.15 to 2.04, median 1.60).
4. **The trend book added on top.** It repairs the known gap: v2 makes 2.9% in months alts rise and 3.2% in months they fall.
5. **15% volatility target** and a no-trade band of 0.2% of the account. Resting orders for 4 hours save about 2.5% a year.

## Rolling results, 1x, real costs, funding and drift trades included
| | CAGR | Sharpe | Max DD | 2022 | 2023 | 2024 | 2025 | 2026 to Nov |
|---|---|---|---|---|---|---|---|---|
| Live book today | 22.0% | 1.31 | 14.6% | +13 | +7 | +36 | +38 | +18 |
| **Machine**: 68 facts, losers included, all chosen by year | **31.8%** | **1.87** | 14.7% | +5 | +35 | +43 | +48 | +30 |
| Machine, no trend and no risk layer | 29.4% | 1.57 | 15.2% | +15 | +12 | +32 | +64 | +28 |
| **v2 grid**: ten best cells chosen by year | **33.1%** | **1.95** | 10.5% | +9 | +26 | +42 | +37 | +52 |
| v2, fixed average of all cells (some hindsight) | 43.0% | 2.50 | 9.8% | +22 | +54 | +46 | +58 | +34 |

The last row is the rule to run, but not the number to expect: I chose its fact groups after seeing 2022-26. Expect the bold rows or less.

## Luck checks
- 2x costs: machine 25.2% a year (Sharpe 1.53, 2022 at -1%); v2 fixed 37.2%. v2 fixed at 4x costs: 26.3%.
- Without its best year (2025) the machine still averages 25.9% a year.
- 150 random books built the same way: mean Sharpe -0.59, best 0.71, against 1.90 for v2 without trend. They trade about 50% more than v2;
  before costs their best is 1.27.
- Bitcoin held at the same 15% volatility: 3.3% a year, drawdown 28.6%.
- Decided at 04, 08, 12, 16 or 20 UTC instead of 00: Sharpe 2.40 to 2.57. One day late: 2.24. No lookahead on four rebuilt dates.
- December 1 to 21, read once after the freeze (`FREEZE_v2.txt`): v2 **-0.99%**, live book -2.24%. Too short to prove anything.

## Leverage (v2 fixed / machine facts with the fixed risk layer)
| | CAGR | Max DD | Worst day | Drawdown over 50% within 3 years, if half the edge is gone |
|---|---|---|---|---|
| 1x | 43 / 35% | 10 / 11% | -4 / -5% | 0 / 0% |
| 2x | 100 / 78% | 19 / 21% | -8 / -10% | 2 / 4% |
| 3x | 174 / 130% | 29 / 30% | -13 / -16% | 17 / 26% |
| 5x | 380 / 258% | 46 / 45% | -21 / -26% | 78 / 85% |

Chance of ending up at half the start within 3 years with half the edge: 0.2 / 1.1% at 2x, 2.7 / 5.1% at 3x. **2x is the most I would run.**
On 2025-10-10, taking every coin's hourly extreme at once, the 1x book was down 22% inside the day. That breaches margin at 4x (v2) or 5x.

## What could break it
- 2024-26 was already read by rounds 17 and 18, and I read it too. Adding trend, the volatility target and the band were my ideas after
  seeing results. The yearly chooser picked among them from the past only, but I wrote its menu.
- About a third of v2's return is funding. Funding alone has lost its power since 2022 (Sharpe 0.12).
- One exchange and one source of edge: who is buying on Binance perps. Forced deleveraging of shorts in a crash is not modelled.
- Take away v2's ten best coins in hindsight (BTC, TRX, SOL, BNB, ETH and five more) and Sharpe falls to 1.07, the machine's to 0.79.
- The trend rule was designed on 2020-23, so its 2022-23 years are not clean. Alone it made only 4.5% a year in 2022-26.
- About 125 coins are held, so an account under roughly $10,000 cannot place the small orders.
- Live use needs 30+ days of open interest and long/short history. Binance's API gives only 30 days, so read the daily archive or store it.

## Dead ends
Ridge regression on all facts (0.10 to 1.03), price facts alone (-0.42 to -0.78), removing shared price moves (at best equal), average trade size,
spot buying, open interest change alone (-0.30), tilting legs with the alt trend (more return, Sharpe down), loss brakes, top 250 coins (0.90).
Splitting the book over three hours looked like Sharpe 3.03. That was false: daily returns with shifted hours smooth each other. Weekly it is 2.52, no gain.

## Files
`a17_chain.py` (rolling proof), `a10_blind.py` (machine), `v2.py` + `core.py` + `lib.py` (rule), `a13_audit.py`, `a14_lever.py`, `a15_clock.py`,
`december.py`. Returns: `returns_flow_machine.csv`, `returns_flow_grid10.csv`, `returns_flow_v2.csv`. 519 rows in `trials.csv` (some are re-reads at other costs).
Order: feats, a0_base, maker, a8_roll, v2, a10_blind, then the rest. Not done: a blind rebuild by a second reader, and market impact.
