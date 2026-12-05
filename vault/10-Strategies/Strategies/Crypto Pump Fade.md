---
type: strategy
status: backtesting
market: crypto
symbols: [60 Binance alts, rule below]
timeframe: 1h
yaml: strategies/crypto-pump-fade.yaml
tags: [strategy, crypto, pump-and-dump, mean-reversion, short]
source: claude
updated: 2026-11-28
---
# Crypto Pump Fade

Built 2026-11-28 for Rassam's pump-and-dump bot ("see which coins are high volatility, moves fast, and use that as an
advantage... you can go long or short"). Evidence: [[2026-11-28 Crypto pump and dump study]]. Concepts:
[[Exhaustion]], [[Mean Reversion Extremes]], [[MAX Effect (Lottery Stocks)]].

## Hypothesis
A coin that pumps hard on its own (not with the market) draws late buyers and leveraged longs; the move fades once
the buying stops. In the study's in-sample half, shorting at the next open after a pump and holding 24 h made +1.4% to
+1.5% a trade net of perp costs and real funding (median +5%, 65% winners), but the worst 10% of trades went 41-48%
against: squeezes. **Out of sample the same rule made +0.7% / +0.2% with intervals across 0: it did not hold.** This
strategy tests one idea taken from the in-sample numbers only: a stop above the pump's high cuts the squeeze tail.

## Why no long side
Long continuation after a pump lost in every in-sample cell at 4 h and 24 h (-0.7% to -1.8% a trade, median -2.4% to
-5.9%) and again out of sample. No long strategy was built ("crypto-pump-ride" does not exist on purpose).

## Market fit
Crypto alts only. Pumps on Binance alts come from listings, narratives and coordinated buying, with no price limits
and 24/7 trading. IDX has auto-rejection limits and a pump rule of its own (backtest/pumps.py), so nothing here ports.

## Rules (signal on the 1 h close, fill at the next open)
- Pump: up 30%+ over 24 bars on 3x the 7-day average volume, or up 10%+ in one bar on 5x the 24-bar average volume
  (quote value = close x volume). A fresh pump only: no pump bar in the 72 bars before. At least $1M traded in 24 h.
- At least 3 of 5 confluences: z-score(50) above 3, BTC under +5% over 24 h, rvol(20) at 3+, upper wick 25%+ of the
  range, RSI(14) at 75+.
- Short only. Stop: the highest high of the last 24 bars plus k x ATR(14). Target 2R. Time stop 24 bars.

## Coins (fixed by rule before any batch)
The 60 coins with the most in-sample study events (all three variants, before the 2026-03-16 cut) that trade spot on
Binance today and fit the batch's symbol form. Only pre-cut data chose them, but needing a spot pair today is
survivorship: coins delisted from spot are not in the list.

## Iterations (in-sample figures only; out of sample not read until the final run)
| # | Change | IS trades | IS exp R | IS PF | IS win | IS max DD |
|---|---|---|---|---|---|---|
| 1 | first version: stop pump high + 1 ATR, time stop 48 | 860 | +0.026 | 1.04 | 41.4% | -28.6% |
| 2 | fresh pump only (72-bar cooldown, as in the study), time stop 24 (the cell that held) | 437 | -0.017 | 0.97 | 41.6% | -18.6% |
| 3 | stop pump high + 3 ATR (half the in-sample fades went 10%+ against before working; 1 ATR was about 3-5%) | 437 | +0.023 | 1.05 | 53.3% | -12.6% |

Iteration 1 re-entered the same pump after every stop (56% of trades lost a full R or more). Stopped after 3 of the
5 allowed iterations: in sample was flat, and the study gave no further in-sample reason to change a rule (the 24 h
and 72 h holds were equal in sample); tuning confluences on flat results would be fitting noise.

## Result (2 out-of-sample looks, both logged)
Batch, `--mode intraday --filter none --end 2026-11-27`, Binance spot 1 h bars (about 720 days), out of sample = the
last 30% of each coin's bars (the first out-of-sample trade was on 2026-04-25), spot taker 0.1% a side, 10 bps slippage (alts), flat funding
0.01% per 8 h on both sides, $10,000 demo account at 1% risk.

| Look | Universe | OOS trades | Exp R | PF | Win | Max DD | Demo | Avg win | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 60 coins by rule (job ac6ae78bbb33) | 136 | +0.194 | 1.49 | 58.8% | -8.5% | $10,000 to $13,136 (+31.4%) | +14.0% | 6/6 | B by the grade code, **not official**: a custom list is excluded from Strategy Grades as selection |
| 2 | Binance top 40 today (job 3ffb4c9d394f) | 41 | -0.038 | 0.92 | 51.2% | -5.9% | $10,000 to $9,920 (-0.8%) | +10.6% | 1/6 | **F (official)**, score 26.6 |

Reports: [[2026-11-27 Crypto Pump Fade BINANCE custom intraday]], [[2026-11-27 Crypto Pump Fade BINANCE Binance top 40 intraday]].

## Verdict: not an edge
- The official grade is F: on today's 40 most traded coins the fade loses (-0.04R, 41 trades).
- The 60-coin result is the out-of-sample half carrying a flat in-sample half: +0.19R out of sample against +0.02R
  in sample (ratio 8.4). Five coins (XAI, CYBER, CTSI, FORM, LA) gave 69% of the out-of-sample R; without the best 5
  trades the expectancy is +0.125R, under the 0.15 gate. June and July 2026 were negative. That is a regime that
  suited fades from late April 2026, matching the study, where the 72 h fade held only in its second half.
- **The batch undercharges the short.** It books a flat 0.01% per 8 h; the study measured real perp funding after
  pumps at about -0.75% per 24 h against the short. With stops near 13% (the average stopped trade lost 13.2%), that
  is about 0.06R a trade, which would put the 60-coin result near +0.13R, under the gate. You cannot short Binance spot
  without margin; the real trade is the perp.
- The batch's in-sample bars run to late April 2026 or later per coin, so they overlap the study's out-of-sample
  window (from 2026-03-16) by at least 6 weeks, and the coin list needs a spot pair today (survivorship).
- Status stays `backtesting`. A paper forward test on the movers scan's `early` and `extended` coins is possible but
  is Rassam's call, not a recommendation: nothing here passed an independent test.

## Status change (2026-11-28)
- 2026-11-28: `strategies/crypto-pump-fade.yaml` set to `status: rejected` ([[Decision Log]] D-094): official Binance top 40 batch out of sample -0.04R over 41 trades (grade F); the +0.19R on 60 hand-picked pump coins came from the out-of-sample half only; vault/30-Research/2026-11-28 Crypto pump and dump study.md.
