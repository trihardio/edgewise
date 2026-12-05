---
type: concept
status: draft
family: Classical
aliases: ['Average down', 'Avg down', 'Cicil turun', 'Tahap beli', 'Batas batal', 'Position repair', 'Drawdown recovery']
detector: edgewise.portfolio.average_down:plan
tags: [concept, classical, execution, risk, drawdown]
source: claude
updated: 2026-12-04
---
# Averaging Down

## Definition
Buying more of a long position that is under water. The average cost falls, so a smaller rebound brings the position
back to break-even. It is a sizing decision on a position that already lost, which is why it goes wrong so often:
the reason to add is usually the cost basis, and the market does not know the cost basis.

The verdict of this note, measured on 2026-12-04: **an add is a new trade and has to earn its place as one.** No add
rule tested on IDX had an edge ([[2026-12-04 Averaging down on IDX]]), and the staged plans this note learns from lost
on the money they put in over their first six weeks ([[2026-12-04 Scorecard of the average-down plans]]). The rules
below cap the damage. They do not create an edge.

## The maths
All of it is in `edgewise.portfolio.average_down`; fees from `config/markets.yaml`.

| Quantity | Formula | Reading |
|---|---|---|
| Gain that undoes a loss L | L / (1 - L) | -20% needs +25%, -35% needs +54%, -50% needs +100% |
| Average after an add | (n1·P1 + n2·P2) / (n1 + n2) | arithmetic |
| Break-even sell price B | cost / (shares × (1 - sell fee)) | the new shares' buy fee is inside the cost |
| Rebound needed | B / price - 1 | compare before and after the add |
| Loss at the cancel level C | cost - shares × C × (1 - sell fee) | for the whole position, old and new shares |
| No-edge odds of B before C | (P - C) / (B - C) | gambler's ruin for a price with zero expected return; gaps ignored |
| The add as a trade | win W = T/fill - 1, loss Lc = 1 - C/fill, net of fees | reward:risk = W / Lc |
| Hit rate the add needs | p* = Lc / (W + Lc) | a price with no edge delivers p* before costs, less after |
| Kelly stake for the add | f* = (W·p - Lc·(1 - p)) / (W·Lc) | zero or negative when p ≤ p*; use half of it |

**What an add really buys.** It moves break-even closer, so the odds of reaching break-even before the cancel level go
up. It also makes the loss at the cancel level bigger. For a price with no edge the two cancel out exactly: the
expected result stays zero before costs and negative after them. Only an edge on the added shares makes averaging
down pay.

Worked example (the module's test fixture): 50 lots bought at 4,000, price now 3,050, cancel level 2,830, targets
3,600 and 3,800, stages 20% above 3,000, 30% above 3,200, 25% above 3,400 of a Rp 20m add budget.

| | Break-even | Rebound needed | Odds of break-even before the cancel (no edge) | Loss at the cancel | The add alone |
|---|---|---|---|---|---|
| Hold | 4,010 | +31.5% | 18.6% | Rp 5.89m | none |
| + stage 1 (13 lots at 3,050) | 3,814 | +25.1% | 22.3% | Rp 6.19m | R:R 2.32, needs 30% hits |
| + stage 2 (18 lots at 3,200) | 3,681 | +15.0% from 3,200 | 43.5% | Rp 6.87m | R:R 1.01, needs 50% hits |
| + stage 3 (14 lots at 3,400) | 3,641 | +7.1% from 3,400 | 70.2% | Rp 7.69m | R:R 0.32, needs 76% hits |

Two things to read from it:
- The break-even odds climb to 70% while the money lost at the cancel level climbs by 31%. Break-even odds are not
  the scoreboard; the account's expected result is.
- **Each later stage is bought higher against the same cancel level, so its reward:risk gets worse.** Stage 3 risks
  17% to make 5.5%. A staged plan needs its cancel level raised as stages fill (to just under the level the last stage
  reclaimed), or the late stages should not be bought.

**Banking the add.** An add sold at its own target takes its profit off the cost of the shares still held
(`avg_if_banked`: 4,000 becomes 3,861 after stage 1 is sold at 3,600). This repairs the position without waiting for
break-even and without keeping the larger size.

## The plan form (five CreepyStocks plans, cut-offs 19 Oct to 2 Nov 2026, read 2026-12-04)
1. **Index gate first.** New money needs the IHSG above a named level on a daily close (5,058.93 for selective
   starters, 5,301.74 for broader adds). A close under 5,058.93 pauses unfilled orders; under 4,841.17 every add stops
   and each position is re-underwritten. At most two starters a session.
2. **Stages ("Tahap 1/2/3")** as a share of the per-stock add budget, never of the account: 10-20%, then 20-30%, then
   20-25%. Each stage needs a daily close above a level, a reclaim that holds on the next close, or a retest of a zone
   that ends up.
3. **Cancel level ("batas batal").** A daily close under it cancels unfilled stages and ends the plan. "Do not wait for
   break-even once the invalidation level is broken."
4. **Caps.** All money added to one stock stays within its first purchase value. 25-50% of the budget is kept back.
5. **Three proofs (Tahap 4).** Price (the trigger closes), volume at least 1.2 × its 20-day average (otherwise the
   starter is cut to 10-15%), flow (Bandar Volume and accumulation/distribution: a paid TradingView script, not readable
   from price bars here).
6. **Execution.** Limit orders, no chasing a stretched candle, the small stage near the close when index and stock both
   hold, a log after the close (close, volume, broker summary, breadth).
7. **Exits.** Trim into the named resistance zones. "Cash is a position."

## Objective detection rule
`python -m edgewise avgdown SYMBOL --avg … --lots … --cancel … --stages 20@3000 30@3200x2 20@3500-3720 --targets …
[--filled N] [--added RP] [--budget RP] [--equity RP] [--gate IHSG_LEVEL] [--hit-rate P]`

Stage text: `20@3000` = 20% of the add budget on a close above 3,000 · `30@3200x2` = the next close must hold it too ·
`20@3500-3720` = a session that trades into the zone, closes at or above its low and not below its open. Triggers read
the last closed daily bar and the one before it. A session still in progress is dropped, so it can never fire a stage.

A stage may carry its own cancel level: `30@3200x2/3050` raises the plan's cancel level to 3,050 once that stage is
bought. It only ever rises (`cancel_after`), which is the fix for the late stages' poor reward:risk: in the worked
example, giving the three stages 2,900 / 3,050 / 3,250 takes their R:R to 5.25 / 2.38 / 1.14 (from 2.32 / 1.01 /
0.32). Stage 3 still fails the 2:1 minimum, so the desk would not buy it.

The move, first match wins:
1. **cut**: the last close is under the cancel level.
2. **add**: the next stage fired and every check passes: a cancel level is set, the index holds its gate, the stage
   buys at least one lot, added money stays within the first purchase value, the stages leave the reserve alone, the
   add alone meets `position.min_reward_risk`, its loss at the cancel level fits `account.risk_per_trade_pct`, and the
   whole position fits `position.max_position_pct`.
3. **trim**: the last add reached its target.
4. **wait** (a stage is left, with the reasons) or **hold** (none is).

`add` means allowed by the plan and the limits. It never means a measured edge.

**Flow (reported, never a check).** The plans' third proof was flow. Free data gives: the Chaikin
accumulation/distribution line over 20 sessions as % of the volume (any market), and on IDX the exchange's own foreign
buy and sell (net over 5 and 20 sessions) and the bid and offer queued at the close, with how much of the position the
closing bid could absorb. Bandar Volume (a paid TradingView script) and per-stock broker summaries are not free.

**Forward test.** `avgdown … --save` keeps a plan in `data/portfolio/avgdown_plans.json`; `avgdown-review` replays every
saved plan on the closed bars since: the fills, the add sold at its target or cut at the cancel level in force, the
adds' net result and the holding's. The paper broker cannot hold an add (D-125), so this is the desk's record.

## Parameters
`config/risk.yaml → average_down`: `max_adds_to_initial` 1.0 · `reserve_pct` 25 · `weak_volume_ratio` 1.2 ·
`weak_volume_stage_pct` 10. The reward:risk, risk-per-trade and position-size limits are the ones every trade plan
meets. All of them are Rassam's to change.

## What is measured
- **IDX event study, 2009-2026** ([[2026-12-04 Averaging down on IDX]]): after a 30% fall from the 60-session high, an
  add trailed other liquid stocks bought the same day in all 27 tests, blind or after a reclaim. Adding doubled the
  share of positions that got back to break-even (20% to about 40%) and still lowered the mean result in 2018-2026.
- **The five plans themselves** ([[2026-12-04 Scorecard of the average-down plans]]): 27 plans, 14 fired, 4 won, 7 were
  cancelled; -7.4% on the money put in, -0.5% on the whole add budget, because the stages were small.
- **Survivorship (2021-2026):** with delisted and stopped stocks in, the blind add fell from -6.9% to -8.7% (-9.1%
  with stopped stocks at zero).
- **Crypto and US** ([[2026-12-04 Averaging down on US and crypto]]): crypto, top 40 as it was with dead coins, no add
  rule beat the same-day market and healthy breadth was again the worst case. US: the only list on hand is today's
  Nasdaq-100, survivors only, so its strong add results are not usable.
- **Not measured:** flow proofs as a filter, raising the cancel level by stage as a rule, US with dead names.

## Variants and where schools disagree
Sources read at abstract or summary level unless marked "read"; list and links in the research note.
- **Never.** O'Neil sells 7-8% under the purchase price and never averages down. "Losers average losers" (attributed
  to Tudor Jones, wording not verified).
- **Only if the thesis holds.** Marks ("Selling Out", read): a lower price is not a reason to sell, a weaker thesis is.
- **It can pay for the informed.** Hedge funds that add after underperformance earned 5-15% a year abnormal
  (Rhinesmith, summary only); Taiwan fund managers who keep buying losers lost 80-120 bp (CFA Digest summary).
- **Theory points the other way.** With a drawdown floor, the optimal holding shrinks as the drawdown deepens
  (Grossman and Zhou 1993). Kelly gives zero stake at zero edge (Thorp, read).
- **Horizon decides bounce or continuation.** Reversal at one week to one month, momentum at 3-12 months, reversal
  again at 3-5 years (Lehmann 1990, Jegadeesh and Titman 1993, De Bondt and Thaler 1985). Drops with news tend to
  continue, drops without news to reverse (Savor 2012). See [[Short-Term Reversal]] and [[Cross-Sectional Momentum]].
- **Stops.** Under a random walk a stop always costs expected return; it pays when returns trend (Kaminski and Lo
  2014, abstract). House result on IDX: [[Scale-In and Stop on Close]].
- **Not the same thing:** cost averaging of fresh cash. A lump sum beat a three-month schedule in 68% of rolling
  years (Vanguard 2023, read). It says nothing about rescuing a loser.

## Pitfalls
- **Break-even has no special status.** People realise 14.8% of paper gains against 9.8% of paper losses, and the
  winners they sell beat the losers they keep by 3.4 points over the next year (Odean 1998). They are 1.5 times as
  likely to buy more of a loser as of a winner (Barber and Odean 1999, read). After a loss, a bet that offers a way
  back to even looks better than it is (Thaler and Johnson 1990).
- **Confirmation costs distance.** A trigger above the price is bought higher, with the cancel level far below. In
  the scorecard a stopped stage lost 7% to 23%.
- **IDX gaps.** The lower price limit is 7% a day (`config/markets.yaml`, valid to 31 Dec 2026; a wider symmetric
  limit from 1 Jan 2027 is reported, not verified). A close under the cancel level can be that far under it, and at
  the limit there may be no bid. `avgdown` prints the next session's floor.
- **Survivorship.** Today's list flatters every add by about 2 points (measured on 2021-2026 with the exchange's
  files, which keep stopped stocks); the verdict holds with them in.
- **Lookahead.** A stage fires on a closed bar only (tested: `test_build_ignores_a_bar_that_is_still_forming`).
- **Leverage and shorts.** The module is long only and assumes no leverage. Averaging into a leveraged or short
  position has a liquidation price, which none of this covers.
- **The paper broker never stacks** a second order on a symbol (D-125), so an add cannot be forward tested there yet.

## Data required
Daily bars (Yahoo, adjusted for dividends), the IHSG, the breadth table (`make breadth`), and the holding itself:
average price and lots, which only Rassam has.

## Links
Used by the Average-Down Desk (`agents/average-down/`) and the workflow `average-down`. Related:
[[Scale-In and Stop on Close]] · [[Kelly Criterion]] · [[Market Breadth]] · [[Short-Term Reversal]] ·
[[Cross-Sectional Momentum]] · [[Portfolio Rules]]
