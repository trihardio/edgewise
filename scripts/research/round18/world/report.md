# WORLD lab report: US, forex, commodities (round 18, 2026-12-22)

## Verdict: null. No sleeve passes. Give this market 0% of the portfolio
The best design book, a volatility-targeted trend tilt over 17 ETFs, had Sharpe 0.80 on 2004-17 and **0.13 on the
sealed 2018-26**, with a 30.3% drawdown. Holding SPY did better (0.63), and so did 60/40 (0.57). The second finalist
adds SPY on FOMC days: 0.91 on design, 0.08 sealed. Both sealed looks are spent, and neither book may be tuned on 2018-26.

All returns are over T-bills, net of 0.05% a side, T-bill + 1.5% on exposure above 1x, and 0.5%/yr on shorts. The
last two rates are my assumptions. Yearly figures are sums, not compounded. Orders fill one full day after the signal.

## The two finalists (`FREEZE.md`, `out/sealed.txt`; design rows from `versions.csv`)
| | F1 design | F1 sealed | F2 design | F2 sealed | Bar |
|---|---|---|---|---|---|
| Sharpe | 0.80 | **0.13** | 0.91 | **0.08** | 0.8 |
| Return a year | 8.9% | 1.7% | 11.0% | 1.2% | |
| Volatility (target 10%) | 11.1% | 13.6% | 12.0% | 14.4% | |
| Drawdown | 19.5% | **30.3%** | 17.2% | **33.1%** | 25% |
| Sharpe at 2x costs | 0.77 | 0.10 | 0.82 | 0.00 (just below) | above 0 |
| Sharpe without the best 10 days | 0.64 | **-0.26** | 0.69 | **-0.30** | above 0 |
| Years positive | 12 of 14 | **5 of 9** | not counted | **4 of 9** | 6 of 9 |

F1 by year, %: 2018 -15.5, 2019 +17.8, 2020 +10.7, 2021 +11.9, 2022 -15.2, 2023 -2.0, 2024 +0.1, 2025 +12.4, 2026 -4.6.

**Why it failed.** Most of the design return was paid for owning bonds, stocks and gold with leverage. The same book
with no signal made 0.57 on design and 0.10 sealed. The trend signal added 0.4% a year sealed (t 0.19). On design it
beat the 95th percentile of time-shifted signals (0.80 against 0.69). Sealed it did not (0.13 against 0.36). By leg,
sealed: bonds -0.7% a year, equity +1.2%, commodities +1.9%.

## At 10% and 15% volatility (sealed)
| | Return over T-bills | Drawdown | Gross, mean / max | 1.5% spread costs | T-bill on the borrowed part |
|---|---|---|---|---|---|
| 10% target | 1.7% | 30.3% | 1.55x / 3.35x | 0.92%/yr | 1.25%/yr |
| 15% target | 2.0% | 43.4% | 2.33x / 5.03x | 2.02%/yr | 3.04%/yr |
| 15% target, gross capped at 2x | 1.4% | 36.0% | 1.73x / 2.00x | 1.13%/yr | 1.94%/yr |

T-bills averaged 2.68% a year. More leverage adds loss, not return. The return column is already net of both financing costs.

## Correlation (`out/corr.txt`)
| | Flow Book daily / weekly / monthly | IHSG daily / weekly / monthly | IDX 52w v10 daily / weekly / monthly |
|---|---|---|---|
| F1 | -0.13 / -0.09 / -0.13 | 0.14 / 0.41 / 0.33 | 0.05 / 0.15 / 0.26 |
| Long-short trend | -0.05 / -0.01 / 0.15 | 0.01 / 0.09 / 0.09 | 0.05 / 0.07 / 0.15 |

Low correlation does not rescue a sleeve with no return. Over 2024-26 the Flow Book alone has Sharpe 1.65 and drawdown
11.3%. With F1 on top: 1.57 and 14.8%. With long-short trend on top: 1.45 and 14.1%. Daily Flow Book and v10 returns come from
`round18/portfolio/daily.csv`; its Flow Book years 2024 and 2025 match the sealed file, and 2026 is 16.7 against 18.0
(that file stops on 27 Nov; I did not trace the gap).

## Every family (55 versions, `versions.csv`; plan in `PREREG.md`)
| Family | Design Sharpe | After 2018 (diagnostic only) |
|---|---|---|
| Trend, 23 ETFs, long-short | 0.13 to 0.38 | 0.19 (3-6-12 months; 7 of 9 years up, dd 32.4%) |
| Trend, long-flat | 0.41 to 0.69 | not read |
| Risk parity, no signal | 0.57 | 0.10 |
| Trend tilt and nine variants (plateau) | 0.54 to 0.80 | 0.13 |
| Carry in bonds and currencies; with trend | 0.33; 0.56 | not read |
| Five-ETF rotation above the 10-month average | 0.61, 0.74 (inside its shifted-signal 95th, 0.85) | not read |
| Sector and country momentum | -0.24 to -0.27 | not read |
| Overnight SPY, QQQ | gross 0.57, 0.92; net -1.85, -1.44 | SPY gross 0.69, net -1.36 |
| Turn of the month | 0.12, 0.14 | 0.27; 6.9 bp a day inside, 4.3 outside |
| FOMC day, SPY | 0.60; 36 bp a day | **-0.16; 3.1 bp against 4.8 on other days** |
| Index pullback (close in the lowest fifth of the range) | -0.89, 0.29 | not read |

- **FOMC drift is gone** in this sample. That fits Kurov, Wolfe and Gilbert (2021), who report it weakened from 2016.
- **Overnight drift still exists before costs.** Two trades a day at 0.05% cost about 25% a year, so it cannot be traded.
- **Turn of the month** pays about 2.6 bp a day more than other days, too little to trade.
- **Trend:** Hurst, Ooi and Pedersen report a net Sharpe near 0.77 for 1880-2013 on far more markets. ETFs gave much less.

## Event protection (ASKS.md)
Halving exposure after a 20% VIX jump, or while VIX is above VIX3M, lowered design Sharpe on both books tested (F1
0.80 to 0.73 and 0.77; rotation 0.74 to 0.67 and 0.72). No cut beat the 95th percentile of 100 random cuts of equal
length. Sealed, on F1: Sharpe 0.13 and 0.03, drawdown 27.0% and 25.5% against 30.3%. That is under the one fifth the
bar asks for, and return falls. No random-cut control was run on the sealed years. Verdict: no protection worth wiring.

## The two ideas the lead added (design 2003-17 only)
Registered after the sealed read of F1 and F2, before running. No finalist place was left, so sealed years are unread for them.
| | Your kill line | Result | As a costed trade |
|---|---|---|---|
| Rebalancing, threshold signal | 20 bp, t 2 | 9.0 bp, t 2.06: **killed** | not run |
| Rebalancing, last 5 days of the month, SPY | 20 bp, t 2 | 25.8 bp, t 3.19: survives | Sharpe 0.63; one day late 0.44; odd quarters 0.11, even 1.08; 2008 is +34.8 points of about 81 |
| Same, SPY less TLT | 20 bp, t 2 | 37.1 bp, t 3.24: survives | Sharpe 0.60; odd 0.20, even 0.96 |
| 10-year auctions, IEF | 10 bp net | -0.6 after, -3.4 before: **killed** | not run |
| 30-year auctions, TLT | 10 bp net | 13.8 after (t 1.35), 34.9 before (t 2.98): survives | short before and long after: Sharpe 0.61, 248 trades, 31 bp each; 2010 is +29.1 points of about 78 |

Survivors clear the kill line but not a finalist's standard. Their t of about 2.3 to 2.4 is what the best of 55 tries gives by
luck, and one crisis year carries each. The rebalancing paper's data (1997-2023) also overlaps both our windows.

## 1R a trade
Not applicable: these are rebalanced books and timed holds with no stop, so there is no R. No version here offers a route to 1R.

## Can the app trade it on paper today? No
The forward bot covers crypto and IDX only (`bot.py: MARKETS`). The paper broker takes one trade at a time with a stop,
and US stocks are a cash account with no leverage. Missing: a monthly target-weight ledger for US ETFs (`flow_book.py`
is the pattern), dividends, financing and borrow charges, and a US-close schedule. Do not build it for this result.

## Data and checks
- Yahoo adjusted ETF closes; FRED rates. ETFs avoid roll jumps but carry real roll cost (USO, UNG). No survivorship-free
  stock list, so no single stocks. The 17 ETFs have no zero opens in either window (`out/audit_*.csv`). Counts are per ETF, not by year.
- Truncation test: weights identical with later bars removed. One day's P&L matches by hand (`check.py`).
- Freeze hashes match after the run (`out/freeze_hash.txt`). An early meeting parser missed three FOMC days; fixed before the freeze.
- **Contamination:** D-176 read weekly direction for 19 of these markets to 2026, and I knew the broad history after 2018.

## Not tested
Futures with real roll and curve carry (no free curve history), single US stocks, IDR pairs, intraday entries, the cached
LSE minute bars, and the K and L survivors after 2017. NQ/ES noise band, LIT and V36 were tested in earlier rounds and not rerun.

## One suggestion to the lead
Leave the world sleeve at zero. If you want one more look here, the 30-year auction trade is the one to freeze, because
it has a dated, public calendar and a named loser. It needs your yes, since this lab has used its two sealed looks.

Sources: [Hurst, Ooi, Pedersen](https://www.TrendFollowing.com/whitepaper/Century_Evidence_Trend_Following.pdf),
[Kurov, Wolfe, Gilbert](https://ideas.repec.org/a/eee/finlet/v40y2021ics1544612320315956.html),
[Harvey, Mazzoleni, Melone](https://www.nber.org/papers/w33554), [Lou, Yan, Zhang](https://researchonline.lse.ac.uk/id/eprint/43120) (search summaries and abstracts, not full papers).
