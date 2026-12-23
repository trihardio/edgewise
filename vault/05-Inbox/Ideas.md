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
`src/lemma` yet. The 8 big crypto coins all correlate ≥ 0.71, so they are one cluster ([[Linear Algebra for Trading]]).
→ next step: add the check to `risk.check` with a test.

### 2026-11-24 · Test the Market Profile "80% rule" #strategy
Open outside yesterday's value area, two 30-minute periods back inside, then traverse to the other side of value
([[Auction Market Theory]]). Folklore says 80%; untested. Clean, computable, needs VAH/VAL in the DSL first.
→ next step: VAH/VAL detector, then a spec for SPY (RTH) and BTC.

### 2026-11-25 · Liquidation flush rebound on crypto perps #strategy
When price closes *through* the nearest estimated long-liquidation cluster ([[Liquidation Heatmap]]), the next 4 hours
rose in all 9 coin × threshold cells on 180 days of Bybit 5-min data (BTC, ETH, SOL; +0.13% to +0.81%, 55–84% up).
The "stop hunt" variant (wick and close back) showed nothing. One downtrend regime, t-stats 0.7–2.8, untested
out of sample.
→ next step: an open-interest input for the backtest engine, then a spec with walk-forward and Monte Carlo on a
longer Bybit history.

### 2026-11-25 · Keep a daily GEX history #research
[[Gamma Exposure (GEX)]] levels cannot be backtested on free data (historical open interest is paid). Append each
US-close GEX snapshot (SPX, NDX, QQQ) to a file instead of keeping only the newest.
→ next step: test after ~6 months whether negative GEX days had wider SPX/NDX ranges and later-day momentum.

### 2026-12-24 · Better predictions, question history, round 21 #feature #research #strategy
A to-do list, not to be started yet. Improve the market predictions for IDX, crypto and world: where it's going to go in the next couple of days, weeks, months and years. Same thing for the stock and coin analysis. Create a history for the questions to the Desk bots: he sent something in the News Desk a couple of minutes ago and can't see what he said before. Same for Pip maybe ("not really, I don't know, I guess that could be one"). Then round 21, another batch of testing, tomorrow or when the Mac is free.
→ next step: three cards in the Inbox of [[Dev Board]]; the question history is built (D-239)
