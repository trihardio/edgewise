---
type: inbox
tags: [inbox]
---
# Ideas inbox

Dump anything here: strategy ideas, features, questions, "what if…". Claude files `/idea …` here too.
Tags: `#strategy` `#feature` `#research` `#question`. When an idea becomes work, it moves to the [[Dev Board]].

## Template
### YYYY-MM-DD · short title #tag
What I'm thinking, in my own words.
→ next step:

---

### 2026-11-24 · Real bar delta from Binance klines #feature
Found while writing the orderflow notes: Binance klines include taker-buy volume, so real delta and CVD per bar are
free; no `data.trades` needed for bar-level orderflow. Today `bar_delta()` / `cvd()` estimate it from the candle and get
the sign wrong about 1 bar in 3 ([[Delta]]). Bybit has no such field.
→ next step: keep the field in the Binance loader, add `delta()` / `real_cvd()` DSL functions with a causality test, and
label the estimate "est." wherever it stays.

### 2026-11-24 · Enforce the correlation-cluster limit #feature
`config/risk.yaml → correlation` (cluster_threshold 0.7, max 3 positions per cluster) is not read anywhere in
`src/edgewise` yet. The 8 big crypto coins all correlate ≥ 0.71, so they are one cluster ([[Linear Algebra for Trading]]).
→ next step: add the check to `risk.check` with a test.

### 2026-11-24 · Test the Market Profile "80% rule" #strategy
Open outside yesterday's value area, two 30-minute periods back inside, then traverse to the other side of value
([[Auction Market Theory]]). Folklore says 80%; untested. Clean, computable, needs VAH/VAL in the DSL first.
→ next step: VAH/VAL detector, then a spec for SPY (RTH) and BTC.
