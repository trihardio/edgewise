---
type: moc
family: ICT
tags: [moc, ict]
updated: 2026-11-23
---
# ICT (Inner Circle Trader): concept map

Each concept gets its own note in `Concepts/` when it's first used (the concept-librarian drafts it).
The **Codify as** column is the starting point for the detector in `src/edgewise/ta`. Shared concepts with
[[SMC]] use one implementation (D-006).

| Concept | One-liner | Codify as (draft) |
|---|---|---|
| [[Market Structure Shift]] (MSS) | Break of the most recent short-term swing *with displacement*, signalling reversal | Confirmed swing (N-bar fractal) broken by a close; breaking candle body ≥ k×ATR |
| [[Displacement]] | Strong, impulsive move that leaves imbalances | Body ≥ k×ATR and range expansion vs the last n bars; often creates an FVG |
| [[Fair Value Gap]] (FVG) | 3-candle imbalance: candle 1 high < candle 3 low (bullish) | Exact 3-bar rule; track fill % and mitigation; min size in ATR |
| [[Inverse FVG]] (IFVG) | FVG that gets closed through and flips role | FVG invalidated by a close beyond it, then retested from the other side |
| [[Order Block]] (OB) | Last opposing candle before a displacement that breaks structure | **Coded:** `in_ob_bull` / `in_ob_bear` (last opposite candle before a BOS) |
| [[Breaker Block]] | Failed OB, broken after a liquidity sweep, that flips role | Swept swing → OB broken by a close → retest |
| [[Mitigation Block]] | Like a breaker but without the liquidity sweep | Same as breaker, no sweep condition |
| [[Liquidity]] (BSL/SSL) | Resting stops above old highs / below old lows; equal highs/lows | Confirmed swing highs/lows; equal highs within x×ATR tolerance |
| [[Liquidity Sweep]] / Judas swing | Wick through liquidity then close back inside | High > swing high and close < swing high (mirror for lows) |
| [[Premium and Discount]] | Above/below 50% (equilibrium) of the dealing range | Dealing range = last confirmed swing low → swing high; position % |
| [[Optimal Trade Entry]] (OTE) | 62–79% retracement of the impulse leg (70.5% sweet spot) | **Coded:** `in_fib_zone(0.62, 0.79)`, [[Fib 0.75 Area]] `fib75()`, [[Golden Zone (Fibonacci)]] `golden_zone()` |
| [[Draw on Liquidity]] (DOL) | Where price is most likely heading next | Nearest untapped HTF liquidity or unfilled HTF imbalance in bias direction |
| [[Kill Zones]] | Time windows with the highest probability of moves (NY time) | Session windows from `config/markets.yaml → ict_killzones` |
| [[Silver Bullet]] | FVG entry inside fixed 1-hour windows (e.g. 10–11 NY) after a sweep | Window + sweep + MSS + first FVG |
| [[Power of Three]] (AMD) | Accumulation → manipulation → distribution within a daily/weekly candle | Open-relative: early move against bias, then expansion with bias. Measured 2026-11-24: the shape is as common as chance on BTC |
| [[Opening Prices]] | Midnight (00:00 NY), daily, weekly opens as reference levels; NDOG/NWOG gaps | From `ta.sessions` |
| [[SMT Divergence]] | Correlated assets fail to confirm each other's high/low | Compare swings across pairs (ES/NQ, BTC/ETH) within a window |
| [[Balanced Price Range]] (BPR) | Overlap of opposing FVGs | Intersection of a bullish and a bearish FVG |
| [[CISD]] | Body close through the first open of the last opposite run: delivery flips | **Coded:** `cisd_bull` / `cisd_bear` |

Also coded (2026-11-23), shared with classical/SMC: [[Supply and Demand Zones]], [[Support and Resistance]], [[SR Flip]],
[[Untested Area After Breakout]], [[Point of Interest]], [[Area of Interest]]. Indicators: [[MACD]], [[RSI]].

## Notes for adapting ICT
- ICT timing is built around **New York time and FX/index futures**. For **IDX** (one exchange session with a lunch break) kill zones need re-deriving: the open, session-2 open and pre-close are hypotheses to test, not rules.
- Crypto trades 24/7, so test whether NY/London windows still matter per coin.
- Many ICT terms are discretionary. The strategy-lab's edge-critic rejects any rule that isn't computable.
