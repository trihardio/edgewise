# Freeze: crypto flow book (written 2026-12-21T21:54:04Z, before any bar from 2024-01-01 on was read by this route)

**Rule.** Each day at 00:00 UTC, on Binance USDT perps. Score = percentile rank of the 7-day mean taker-buy share minus
percentile rank of the 3-day mean funding. Long the top fifth, short the bottom fifth, each leg 50% of the book, inverse
30-day volatility inside a leg. Average of four books: universe top 40 and top 80 by 30-day median volume (at least
$2M, 30+ days old), held 7 and 14 days in overlapping daily tranches. Costs 0.05% + 2 / 10 bps a side, real funding.

**Design, 2020-09 to 2023-12:** Sharpe 1.88, +32.7% a year, max drawdown 14.0%, 68% of months up; 2x costs 1.54.
By year +27, +59, +14, +8: it decays. 54 versions were run before this one (median Sharpe 1.24, all above 0). 1 of 40
shuffled books beat it.

**My expectation:** weaker than design, Sharpe about 0.8.

**Pass on 2024-01-01 to 2026-11-30, primary only:** Sharpe at least 0.8 at 1x cost, above 0 at 2x cost, at least 2 of
the 3 years up, max drawdown at most 25%. Two secondaries are read at the same time for information and cannot pass by
themselves: S1 = taker flow alone (same four books); S2 = taker, funding, 90-day high and close location, top 40 only.

Code: book.py c5de524354f42fa7;edge_map.py a9229b058fe244f1;audit_book.py b2eec37a0a867d43;
