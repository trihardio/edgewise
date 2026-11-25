---
type: strategy
status: rejected
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:TLKM, IDX:ASII, IDX:ADRO]
timeframe: 1h
yaml: strategies/idx-intraday-vwap-reclaim.yaml
tags: [strategy, intraday, idx, vwap]
source: claude
updated: 2026-11-25
---
# IDX Intraday VWAP Reclaim

Built 2026-11-25 for Rassam to refine (he asked for strategies from Elliott waves, AB=CD and the other learned concepts, with targets of at least 3-5% a trade intraday and 10-15% swing). Concept: [[VWAP]]. Measured background: [[2026-11-24 IDX Brief day-by-day]].
Strategy Tester: grouped under IDX stocks, intraday mode. Long only, hourly bars, target +4%.

## Hypothesis
Above the day's VWAP, the average buyer of the day is in profit. A stock in an uptrend that dips under the day's VWAP and
closes back above it has absorbed the selling. Buy that reclaim, after the first hour has passed.

## Market fit
IDX stocks on the hourly chart. The vault measured that the day's high falls in the first hour on 64% of stock-days and
that buying the open buys the top of the day on average. So this waits for the first hour to pass. A 4% target needs
movement, so the hourly ATR must be at least 1% of price. Long only because IDX retail cannot short. Yahoo keeps about 2
years of hourly bars, so the test starts 2025-01-01. The tester's intraday mode caps the hold at 3 trading days (21
hourly bars).

## Rules (signal on bar close, fill at next open)
- After the first hour: `hour('Asia/Jakarta') >= 10`. The 09:00 bar never signals.
- Reclaim: the previous hourly close was under the day's VWAP (`prev(close,1) < prev(vw,1)`, `vw = avwap('D')`) and this
  close is above it (`close > vw`).
- Uptrend: `close > ema(close,70)` (70 bars, about 10 days).
- Movement: `atr(14) / close * 100 >= 1.0` (hourly ATR at least 1% of price).
- Score only (does not gate, `min_score: 0`): volume above 1.5x the 20-bar average, `rvol(20) > 1.5`.
- Stop: -2%, so a win is twice a loss. Target: +4%. Time stop: 21 hourly bars. Long only.
- Risk: 1% of equity per trade, position capped at 20% (`config/risk.yaml`).
- Costs: market (fees, slippage, IDX lot of 100 shares).

## Evidence
From [[2026-11-24 IDX Brief day-by-day]] (in-sample, liquid stocks):
- On hourly bars the day's high falls in the first hour on 64% of stock-days and the low on 54%.
- The open-to-close move averages -0.19% (Yahoo list) or -0.10% (exchange data). The overnight gap averages +0.14%.
- Dip-buying with limit orders under the close lost 0.3% to 0.6% per fill after fees. The fills are the days that keep
  falling.
- An IDX round trip with fees and one tick each way costs about 1.3%.
- Not tested there: entries after the first hour with hourly stops. This strategy is that untested case. The VWAP
  reclaim itself, the 70-bar trend and the 1% ATR floor are reasoned, not measured.

## Status
Tested 2026-11-25 on All IDX (838 stocks, intraday, hourly bars, last 2 years): **no edge.** 22,236
out-of-sample trades at -0.51R (PF 0.46, win rate 26%), average trade -1.0% net, only 22% of trades reached 3%;
liquid stocks alone -0.37R; 49 of 832 stocks positive. The VWAP reclaim after the first hour does not escape the
negative intraday drift the brief measured. Report: [[2026-11-24 IDX Intraday VWAP Reclaim IDX All IDX intraday]].

## Ideas to refine
Change one thing at a time. The YAML header gives the tunable ranges.
- Target: 3% to 5%. A 4% target leaves about 2.7% after a 1.3% round trip, under Rassam's 3% floor, so try 5%.
- ATR floor: 0.8% to 1.5%. A higher floor means fewer, faster stocks.
- Trend filter: the 70-bar EMA. Try 35 bars (about 5 days) or drop it.
- Volume score: make `rvol(20) > 1.5` a gate instead of a score.
