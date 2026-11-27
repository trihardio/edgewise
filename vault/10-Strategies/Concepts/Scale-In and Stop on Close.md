---
type: concept
status: draft
family: Classical
aliases: ['Cicil beli', 'Buy zones', 'Tranche entry', 'Closing stop', 'Breakdown stop', 'Action by price band', 'Trade states']
detector: edgewise.research.quality:bands
tags: [concept, classical, execution, risk]
source: claude
updated: 2026-11-26
---
# Scale-In and Stop on Close

## Definition
The plan form used by the Indonesian research desks read on 2026-11-26 ([[Analyst Report Playbook]]):
- **Buy zones in steps** ("cicil beli"): two or three price areas, bought in parts as price comes down to them.
- **Stop on a close** ("breakdown"): the position is cut when a session closes below the level. A dip under the level
  that closes back above it is not a stop.
- **Targets in steps**, with part of the position sold at each.
- **Trade states** (Fortis): Watchlist (waiting for every confirmation), Active (bought, neither target nor stop
  hit), Running (risk secured, stop at break-even, profit taken in steps).
- **Action by price band** (the INOV memo): a table that says what to do in each price range, each with its condition.

## Objective detection rule
`edgewise.research.quality.bands` builds the action table from closed daily bars:
main support = the 60-session low, risk limit = the 250-session low, the middle zone = between the 20- and
50-session averages, first target = the 60-session high, stretch = the 250-session high. Seven bands follow:
limit risk, no new buying, buy zone (stop under main support), watch and hold, add only on proof, take part profit,
re-rate. The band holding the last close is marked.

It is a reading aid. It is not a tested strategy and not a trade plan: a plan still needs the thesis, the size and
the strongest case against.

## Parameters
| Name | Default | Notes |
|---|---|---|
| main support, first target | 60 sessions | low and high |
| risk limit, stretch | 250 sessions | low and high |
| middle zone | 20- and 50-session averages | clipped to lie between support and the first target |

## Variants and where schools disagree
- **Stop on a touch** against **stop on a close.** A touch stop loses less on a real breakdown and is shaken out by
  a dip. A closing stop survives the dip and loses more when the close is far below the level.
- Averaging down into a falling stock is the opposite of adding to a winner. The desks do the first; the trend
  strategies measured in Edgewise do the second.

## Pitfalls
- **Averaging down raises the loss when the stop is hit**, because every step was bought above it. With three equal
  steps the loss at the stop is the average of three distances, not the last one. Size each step so the whole
  position at the stop is within the risk limit in `config/risk.yaml`.
- On IDX a stock can gap to its lower price limit, so a closing stop is not a guaranteed exit price.
- The backtest engine's stops act on a touch. A closing stop is not an option of the DSL yet, so no Edgewise strategy
  result describes this plan form.

## Evidence
The calls in the reports, scored on 2026-11-26 ([[2026-11-26 Scorecard of the reference reports' calls]]), n = 8:
- No call reached its first target inside its own stated horizon. Five were stopped on a close. Mean result inside
  the horizon -3.8% net of costs, against -2.1% for the index over the same windows.
- **The stop rule changed one result completely:** MAPA made +17.9% with a closing stop and lost 10.4% with a touch
  stop. One case, so it shows the two rules can differ, not which is better.
- Four of the five May 2024 first targets were reached later, three of them only after the stop had fired. The
  levels were not wrong for ever; the plan could not hold them.
- Eight calls from three dates is far too few to grade the method. It is enough to refuse to treat a published buy
  zone as evidence.

## Measured (2026-11-26)
Event study, liquid IDX stocks, daily bars 2021-11 to 2026-11, net of 0.6% per round trip, tick size and limit-down not modelled ([[2026-11-26 Stop on close and scale-in on IDX]]):
- Buy near support in an uptrend (n = 907): a close stop is worse than a touch stop by 0.72 pp per trade in sample (95% interval -1.18 to -0.15) and 1.20 pp out of sample (interval -2.79 to +0.37). 99th percentile loss 23.5% to 31.8% against 15.3% to 16.0%.
- It hurts most with breadth below 35%: -3.81 pp out of sample (n = 99). New 60-day highs (n = 1,019): no measurable difference.
- Scale-in (2%/4% bids, n = 621): better on capital deployed, worse on the full 3 units in every rule and sample. The declared 4%/8% design had only 46 trades.

## Data required
Daily bars. For the scorecard: the publication date and the levels of each call.

## Used by
- The Brief's Stock analysis tab (Technical, "Action by price band").
- The Trade Planner and the Research Analyst, as the form of a plan. Sizing stays with `risk.check`.
- Not built into the engine: measured on 2026-11-26, a closing stop was worse on buy-zone entries and no different on
  breakouts, and buying in steps did not beat one entry on the capital intended (see Measured above, D-077).
