---
type: strategy
status: idea        # idea | spec | backtesting | rejected | forward-testing | live | retired
family:             # ICT | SMC | Orderflow | Classical | Quant | Hybrid
markets: []         # idx | us | crypto
timeframes: []
code:               # src/edgewise/strategies/<family>/<name>.py
backtests: []
tags: [strategy]
source: claude
updated: {{date}}
---
# {{title}}

## Edge hypothesis
Why should this make money? Who is on the other side, and why do they keep losing?

## Concepts used
- [[ ]]

## Universe & timeframes

## Session / time filter

## HTF bias rule

## Setup conditions (all must be true, all computable)
1.

## Entry trigger

## Stop loss

## Exits (targets, time stop, opposite signal)

## Trade management (break-even, partials, trailing)

## Position sizing
Risk % per trade via `risk.size` (see `config/risk.yaml`).

## Filters (news, volatility regime, liquidity)

## Parameters
| Name | Default | Range | Why |
|---|---|---|---|

## Expected profile
Win rate ~ · avg R ~ · trades/year ~

## Known weaknesses / failure modes

## Results
| Run | Period | IS / OOS / WF | Trades | PF | Max DD | Expectancy (R) | Verdict |
|---|---|---|---|---|---|---|---|

## Changelog
- {{date}}: created
