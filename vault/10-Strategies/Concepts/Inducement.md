---
type: concept
status: draft
family: SMC
aliases: ['IDM']
detector: none (needs edgewise.ta.structure swing_high / swing_low at two fractal sizes)
tags: [concept, smc]
source: claude
updated: 2026-11-24
---
# Inducement (IDM)

## Definition
SMC's name for minor liquidity that sits in front of the real [[Point of Interest]]. It is the **first valid internal
pullback** inside a leg. Early traders enter there and put their stops just behind it. Price takes that liquidity first,
then reaches the POI. The idea: if the obvious minor level has not been swept yet, the POI behind it is less likely to
hold on first touch. ICT calls the same mechanism a [[Liquidity Sweep]] of internal structure.

## Objective detection rule (draft)
Bullish setup (price pulling back down toward a demand POI after a bullish [[Break of Structure]]):
1. Swing structure: fractal n_swing (5). Internal structure: fractal n_int (2), see [[Internal vs Swing Structure]].
2. After the BOS bar, IDM = the first confirmed internal swing low that forms above the POI. Inside bars do not count.
3. IDM taken = a later bar's low < IDM level.
4. The setup is valid only after the IDM is taken. Entry: at the POI, usually after an LTF [[Change of Character]].
Bearish mirrors it.

## Parameters
| Name | Default | Notes |
|---|---|---|
| n_int | 2 | internal pivot size |
| n_swing | 5 | swing pivot size |

## Variants and where schools disagree
- CHoCH-inducement vs BOS-inducement (the first pullback before each kind of break).
- Some schools *require* the IDM sweep before the POI; others say price can reverse at the IDM without sweeping it.
- "First valid pullback" has no single definition (minimum size, whether one-candle pullbacks count).
Sources: LuxAlgo library, innercircletrader.net and community guides (read 2026-11-24). All are practitioner definitions;
no empirical test of predictive value was found.

## Pitfalls
Internal pivots confirm n_int bars late. Several candidate IDMs per leg; this rule keeps the first. Defining the POI
first, then the IDM, avoids hindsight labelling.

## Data required
OHLCV, any market.

## Used by
- The typical SMC sequence in [[SMC]]: HTF POI → inducement swept → LTF CHoCH → entry.
- Confluence item 3 in the trade planner ("Liquidity taken first (sweep / inducement)").
