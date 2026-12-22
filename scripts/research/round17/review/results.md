# Blind replication of the taker + funding book (2026-12-22)

Written before opening any other file in round17 except BRIEF.md. Code: build.py, engine.py.
```
cost 1x 2020-09..2023: Sharpe 1.88 ret/yr +32.9% maxDD -14.3% months+ 65%
   price +27.0% funding +12.3% cost -6.4% turnover/day 0.124 | four books 1.74 1.71 1.91 1.63
cost 1x 2024..2026-11: Sharpe 1.72 ret/yr +29.9% maxDD -10.3% months+ 66%
   price +24.9% funding +11.7% cost -6.7% turnover/day 0.133 | four books 1.10 1.73 1.75 1.89
   by year 2020:+26.9% 2021:+61.6% 2022:+14.2% 2023:+7.0% 2024:+35.1% 2025:+34.6% 2026:+17.6%
cost 2x 2020-09..2023: Sharpe 1.52 ret/yr +26.5% maxDD -18.6% months+ 62%
cost 2x 2024..2026-11: Sharpe 1.34 ret/yr +23.2% maxDD -11.8% months+ 63%
   by year 2020:+24.7% 2021:+55.0% 2022:+7.9% 2023:+0.9% 2024:+28.7% 2025:+27.7% 2026:+11.2%```
Choices the task left open: floor(20% x scored coins) a leg; 30-day median needs 25 values; coin must have traded the day before; an ended coin exits at its last close; cost on change of target weight; the four books each pay their own costs (no netting).
Tue Dec 22 05:56:36 +08 2026

## Attacks (still blind)
```
truncation: largest weight difference over 20 days x 2 books 0
placebo top80/7d Sharpe mean [-0.9  -1.06] sd [0.48 0.79] max [0.15 1.08]
IS block-bootstrap Sharpe 5/50/95% [0.93 1.91 2.84]
OOS block-bootstrap Sharpe 5/50/95% [0.88 1.8  2.66]
taker minus own 90d mean + funding       IS  1.57  +23.9% | OOS  1.34  +19.4%
slow 90d taker level + funding           IS  1.24  +23.1% | OOS  1.45  +26.7%
without BTC ETH BNB TRX                  IS  1.65  +29.8% | OOS  1.50  +24.2%
equal weight in legs                     IS  1.93  +36.8% | OOS  1.16  +29.0%
vol floor 3%                             IS  1.88  +32.8% | OOS  1.82  +30.7%
volume floor $10M                        IS  1.92  +34.7% | OOS  1.72  +29.9%
signal one day older                     IS  1.64  +28.6% | OOS  1.73  +29.5%
signal 7 days older                      IS  0.95  +16.8% | OOS  1.52  +25.5%
by half-year 2020H2:+27.0% 2021H1:+42.7% 2021H2:+19.3% 2022H1:+11.3% 2022H2:+3.3% 2023H1:+5.5% 2023H2:+1.9% 2024H1:+6.7% 2024H2:+28.8% 2025H1:+26.9% 2025H2:+8.2% 2026H1:+13.1% 2026H2:+4.9%
funding pnl: share from |daily funding|>0.5%/day 0.4 orders/day >$5 at 100k 62.9

[exited with code 0]
```
attack1.py, attack2.py, attack3.py print the variant, concentration, beta and capacity tables.

## Comparison with the original (opened after the numbers above were saved)
```
original, rerun                                IS  1.88  +32.7% | OOS  1.67  +29.2% dd -11.3%
mine, netted                                   IS  1.91  +33.3% | OOS  1.75  +30.4% dd -10.3%
bybit columns 174 weight ever in them 0.0
bybit coins taking a top-80 slot, mean/day: IS 0.08 OOS 0.32
original weights on my P&L                     IS  1.89  +33.0% | OOS  1.67  +29.2% dd -11.3%
daily corr 0.9944 mean abs weight gap per day 0.108
largest daily gaps [('2022-02-28', 0.0092), ('2024-03-02', 0.0062), ('2025-11-07', -0.0058), ('2025-12-31', 0.0058), ('2025-10-25', 0.0057), ('2022-06-07', 0.0051)]
days with weight in a data hole 5 max weight 0.364 holes in OOS 0
original, Bybit-only coins out of the ranking  IS  1.87  +32.6% | OOS  1.67  +29.3% dd -11.1%
shuffled, ensemble (n=12): IS mean/max -0.53 0.75 OOS -0.27 0.72 names held IS 5.0 real 71.0
```
Original: design Sharpe 1.88 / 1.54 (1x / 2x), sealed 1.67 / 1.31. This replication: 1.88 / 1.52 and 1.72 / 1.34. Every gap is under 0.1.

Main faults: the shuffle control in audit_book.py holds about 5 names against 71 in the real book, so it is not a matched control; H1 2024 funding was already read by round 10 (ledger row B07); most price profit sits in few coins; see the hand-back for the ranking.
