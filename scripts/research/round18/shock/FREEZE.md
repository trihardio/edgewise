# Freeze, crypto shock lab (2026-12-22T02:42:55Z, before this lab loaded any bar from 2024-01-01 on)

Code: sha256 of `cat guard.py stops.py events.py panel.py` starts fcf99d85549be2a7. Two finalists, one read each. Versions run: versions.csv.
Contamination: the base rules were read on 2024-26 in round 17 (Flow Book from 2024-01, listing short from 2024-07; its 2024 H1 was
that lab's design). No earlier read looked at these two overlays or at these events.
Exception known before the read: out/depth_2023 used R of listing trades entered in 2023, some of which closed in early 2024.

## A. Flow Book, no new entries for 7 days after a liquidity-loss event (`guard.py`)
Event LIQ: hour range / hour volume, median of the 80 most traded perps, 3 robust sigma above its past 30 days.
Design 2020-09 to 2023-12: Sharpe 1.88 to 2.30, drawdown 14.0% to 9.6%, +32.7% to +34.8% a year; percentile 99 of random guards.
Expected: Sharpe up about 0.1, because 20 Flow Book overlays were tried and the best was taken.
PASS needs all of: (1) Sharpe at least 0.15 above base, or drawdown at most 0.8 of base with at least 95% of base return;
(2) Sharpe above the 95th percentile of 200 random guards with the same days off; (3) positive at 2x costs; (4) 2 of 3 years positive
and still positive without the best 10 days; (5) drawdown at most 25%.

## B. Listing Decay Short v0, stop only on a 4-hour close beyond it (`stops.py`, frozen names in FROZEN_STOPS.txt)
Design entries 2020-06 to 2023-10, 149 trades: +0.264R to +0.379R a trade, 11.8R to 17.0R a year, drawdown 1.9% to 1.3%, every year
better; worst trade -1.62R to -1.88R. A stop simply 1.25x wider gained +0.077R, so it is not only width.
Expected: gain of +0.03R to +0.08R.
PASS needs all of: (1) mean gain above 0 and total R a year above base; (2) drawdown at most 0.8 of base, or yearly Sharpe of monthly
R up by 0.15; (3) backtest_gates of config/risk.yaml: 100+ trades, PF 1.3, 0.15R, drawdown, at least half the design R, positive at 2x costs;
(4) gain above 0 in 2 of 3 years; (5) mean R still positive without the best 10 trades.
