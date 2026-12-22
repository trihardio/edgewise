# Freeze, 2026-12-22, before any 2025+ fundamentals table was downloaded or any 2025+ return was read by this lab
Code hash (final.py + book.py + xlib.py): 40bd75bc0f7dff1babacd7669d60996f5aebc5e5191a7afb086a912570ff8e64
Data: exchange summaries, exchange monthly ratio table, Yahoo dividends (10% tax). Universe: traded on 90% of the last 20 sessions, Rp 1 bn+ a day,
price Rp 60+. Decision at the close of the 10th session of each month on the table of the month before; trades at the next session's close.
Score = mean percentile rank of the facts. Buy the top 15 not held; sell a name when it leaves the top 30. Slice = exposure x account / 15.
- **F1**: quarterly profit against the same quarter a year ago over market value (SUE), 12-month profit yield (EP), ROE. Exposure 60% (chosen so the
  design drawdown is under 25%).
- **F2**: SUE, EP, closeness to the 250-session high. Exposure 100%. Contamination: price closeness to the high was known from other labs to pay in 2025.
Costs 0.15% / 0.25% plus one tick a side; 2x doubles all. Limit-locked closes do not fill. No market gate (gates hurt F1).

| Design 2021-04 to 2024-12 | CAGR | Sharpe | DD | 2x CAGR | without best 10 days | IHSG not bull | random books p95 CAGR |
|---|---|---|---|---|---|---|---|
| F1 | 16.5% | 1.22 | -23.3% | 13.1% | +9.4%/yr | -4.5%/yr | 6.7% |
| F2 | 30.2% | 1.41 | -23.6% | 24.3% | +17.9%/yr | -5.3%/yr | 13.2% |

Weak points known now: even-quarter Sharpe of F1 -0.05 and F2 0.48 (market tier -1.22); 5% of names make most of the money; 43 versions run.
Sealed window: 2025-01-01 to 2026-12-11, read ONCE. Pass (brief): Sharpe >= 0.8, return > 0 at 2x costs, two thirds of years positive (so both),
drawdown <= 25%, positive without the best 10 days, above the 95th percentile of 60 random books. Anything less is reported as failed.

Amendment before the read (metadata only, no return seen): the 2025-12 table's statement-date column holds filing days (31, 30, 29 October 2025), so
the loader skips any table with under 80% quarter-end dates. Design is unchanged (no design table is touched). New code hash: eb2f458dc59aef3a3f4aab54466e34bf4b06f8c3a24a64e696efdbe88fc24ccb
