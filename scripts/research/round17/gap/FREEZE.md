# Freeze, price gap lab (written 2026-12-22 before any bar after 2023-12-31 was read by this lab)

Code: sha256 of `cat engine.py common.py inventory.py hot.py m1_events.py` starts with **09ad7eeee64b8253**. Two rules, one read each, window 2024-01-01 to 2026-11-27.

## A. Crash-gap inventory (`inventory.py`)
The rule is the docstring of inventory.py: 30 pairs long spot / short perp, opened with the gap under 0.2% and 7-day and 3-day funding above 0; closed at a
crash gap of -1.5% (closed minute, filled at the next minute's mean price less 0.35%), at 3-day funding under -0.10% a day, at 1.35x the entry price, or after 120 days.

Design (2020-09 to 2023-12): +15.2% a year on the whole account, drawdown 0.59%, green days 70.4%, weeks 90%, worst day -0.43%, 334 trades a year, win 73.7% (break-even 19%), net +1.70%; 2x cost +8.8%; 2022 +3.5%, 2023 +7.9%;
without the crash exit +12.2% a year, green days 67.5%.
Expected sealed: +4% to +9% a year (2022-23 level, 2021 will not come back), green days 60 to 73%, drawdown under 1.5%.
PASS needs all of: return above 3% a year at 1x cost and above 0 at 2x; green days 60%+; every calendar year above 0; drawdown under 3%; more return than the same book without the crash exit.

## B. Hot-funding pair (`hot.py`)
The rule is the docstring of hot.py: opened at an expected rate above 0.30% a stamp, out under 0 or after 5 days.
Design: 92 trades a year, win 86.9% (break-even 19%), net +1.74%, 2x cost +1.04%, green days 69.1% of the days with a position, +6.1% a year, drawdown 0.22%; 299 of 305 trades are in 2020-21, the 6 of 2022-23 all lost.
Expected sealed: 20 to 150 trades, most in early and late 2024.
PASS needs all of: 20+ trades; win rate 15+ points above break-even; net above 0 at 1x and 2x cost; green days 60%+.

Checks outside the pass rule: 60 crash exits of the sealed book rebuilt from trade files (tick_exit.py sealed 60).
