---
type: strategy
status: backtesting
market: idx
symbols: [IDX:BRPT, IDX:ANTM, IDX:MDKA, IDX:ERAA, IDX:PTRO]
timeframe: 1d
yaml: strategies/idx-year-high-leaders.yaml
tags: [strategy, swing, idx, regime, momentum]
source: claude
updated: 2026-12-25
---
# IDX Year-High Leaders

Built in round 22 (lab rule_files, [[2026-12-25 Strategies round 22]]). **The same bet as the 52-week Leaders paper account** (daily correlation 0.65 to 0.73): they win and lose together, so do not
run both at full size. It exists so the Tester and the Screener can show that idea.

## Hypothesis
Stocks that rose a lot for their usual swing, and still sit near their year high, tend to keep rising while the market is not in a bear phase. [[IDX 52-Week High Hold]] buys only on the breakout day and
misses stocks when the account is full. This one may buy on any day the state holds.

## Rules
- IHSG is not in the bear regime.
- The 12-month gain is more than 3 times the yearly swing.
- The close is within 5% of the highest close of 250 sessions.
- The 50-day average is above the 200-day, and the close is above the 50-day.
- Up less than 20% in 5 sessions.
- Sell after a close 2.5 ATR(22) under the highest close of 22 sessions, or under the 100-day average. Stop 5 ATR(14). No target.
- Ten slots of 10% (risk 3%, position at most 10%). At 1% risk and 20% positions the lab made only about 18% a year.

## Evidence (`scripts/research/round22/review_rule_files/report.md`, verdict WEAKER)
- Reviewer, rolling yearly choice 2013 to 2026: **27.9% a year, Sharpe 1.65, worst fall 26.0%**. The lab claimed 34.9, 1.70 and 23.4.
- The file with its rule fixed: 31.5, 1.64, 27.2.
- By year: 2013 9.5, 2014 -1.7, 2015 -1.4, 2016 62.7, 2017 25.9, 2018 2.2, 2019 -0.8, 2020 -3.1, 2021 169.3, 2022 12.6, 2023 7.7, 2024 55.2, 2025 216.9, 2026 -9.3.
- App grade A (85.1): 430 out-of-sample trades, +0.45R, 39.5% wins, profit factor 2.69. The grade flatters it: plan on the reviewer's figure or less.

## Against it
- 2016, 2021, 2024 and 2025 made nearly all of it. Without 2025: 19.2% a year.
- The two highest strength floors were added after the first results were seen. Without them: 23.5% a year with a 37.3% fall.
- Double costs: 22.7% a year with a 46.5% fall.
- The ten best of 741 trades give 37% of the summed return.
- Up to 46 dead companies are still missing before 2020.
- IHSG has been in the bear regime since April 2026 (last signal 6 April), so it holds cash.
