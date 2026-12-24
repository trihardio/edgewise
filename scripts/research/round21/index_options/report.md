# index_options: US index options with two keys (2026-12-24)

**Verdict: one MOONSHOT, no WIN.** Selling index options on the two keys does not pay after costs. The same idea in VIX futures (through SVXY) earns 6.9% a year,
less than the S&P 500 held at the same volatility (7.5%). It adds something only on top of an S&P holding.

## What was tested (10,122 versions, `trials.csv`)
| Idea | Result after costs |
|---|---|
| Crypto's rule: sell when VIX is high and stocks move as one | Wrong way round for US stocks. Sold SPY straddles lose in that corner (4 weeks, hedged: -0.25% of the index a trade) |
| 5 Cboe option indexes and their basket, delta-hedged, gated by both keys, yearly choice (1,008 versions) | Dead: Sharpe -0.07 (on/off) and -0.02 (21-day ladder) since 2006 |
| Learner on VIX futures and option indexes (60) | Dead for options: basket Sharpe -0.09 to -1.55 |
| VIX futures hedged with the S&P (yearly choice) | Dead: Sharpe 0.11, -0.33 since 2019 |
| Real SPY quotes 2020-26 from DoltHub, 9 structures, sold at the bid, 190 entry days | Gate days beat other days in 9 of 9 structures at 2 weeks, 8 of 9 at 4 weeks and 6 of 9 at 8 weeks, but profit is too small: 4-week straddle +0.10% of the index, t 1.1 |
| **Short VIX futures through SVXY while VIX is low but correlation is not** | MOONSHOT below |

Full option prices before 2019 are not free. The SPY quotes are end of day, one entry day every one or two weeks, starting in 2020.

## The survivor: "calm, not asleep"
**Rule.** VIX key: share of the last w closes at or below today's VIX. Correlation key: the same rank of a stock-correlation measure. w = 126, 252, 504 days, or the mean of 126 and 252.
Correlation measures: 21- and 63-day average pair correlation of the 9 old sector SPDRs, dividends included; Cboe COR3M; Cboe COR1M; mean of the four ranks. A version = w, measure, VIX above or below
.3 to .7, correlation above or below .2 to .7, long or short: 4,800. On the first of every month, rank the allowed versions by Sharpe on VIX futures since September 2006 (days before
that date only), keep the best 2%. Each such choice runs a year, so twelve run side by side. Weight = share of kept versions that say short minus share that say long, not below zero,
averaged over the twelve, in tenths. Known at close t, traded at the close of t+1. SVXY = 100% of the account x weight (50% before 28 February 2018, when the fund was -1x), the rest in T-bills.
**Publication dates:** COR3M may be used from July 2021 and COR1M from 18 July 2022, when Cboe first published them. With their back-history the book looked better: 9.2%, Sharpe 0.82.

| 2010 to 21 December 2026 | CAGR | Sharpe | since 2019 | worst fall | worst day |
|---|---|---|---|---|---|
| **Book, size 0.5** | **6.9%** | **0.68** | 8.6% / 0.66 | 9.7% | -4.9% |
| at 2x costs / one more day late | 6.3% / 6.8% | - / 0.64 | | | |
| S&P 500 at the same volatility | 7.5% | 0.75 | 9.4% / 0.73 | 17.0% | -5.2% |
| VIX key alone (best 2 of 80), same volatility | 6.6% | 0.65 | 6.9% / 0.49 | 12.7% | -4.1% |
| S&P 500 | 13.7% | 0.75 | 16.2% / 0.73 | 33.7% | -10.9% |
| T-bills | 1.5% | | 2.8% | | |

By year: 2010 9.1, 2011 -2.3, 2012 19.7, 2013 7.6, 2014 1.5, 2015 0.5, 2016 9.3, 2017 7.2, 2018 -1.9, 2019 9.5, 2020 2.5, 2021 9.8, 2022 0.8, 2023 27.2, 2024 5.5, 2025 15.6, 2026 -0.3.
Without the best year (2023): 5.7%. 183 spells in the market, 44.3% won, five best spells = 66% of the profit. 2010 to 10 October 2011 uses futures settlements; SVXY's real prices after that.

**Correction, 24 December, midday.** The first version (7.4%, Sharpe 0.70) used sector prices without dividends. The reviewer found it; `calm.py` now includes them and the numbers of the book
here are new. The reviewer's own rebuild gives 7.0%, 0.69.

**Luck** (`keys_luck.py`). Same weights slid in time: 3.4% did as well. Whole yearly choice redone on slid returns (200 runs, futures): 0.5% as good since 2010, 4.5% since 2019.
**Refit month.** The twelve single-month books earn 6.3% to 7.6%, Sharpe 0.58 to 0.74.
**What the second key adds.** Over the VIX key alone +1.0% to +1.7% a year, t 1.0 to 1.6: not proven. The reviewer gets +0.4% to +0.5%, t 0.4 to 0.5. Realised volatility "not low" does the same job as correlation.
**On top of the S&P:** extra return beyond its S&P exposure 3.0% a year, t 1.7. S&P plus the book at size 0.25: 16.5% a year, worst fall 35.2%; S&P geared to the same volatility: 15.1%, 37.2%. Better in all four sub-periods.

## Tail: this decides the size
Weight on 5 February 2018 was 0.1 and zero on the 6th, so the history contains no full hit. **The escape was one session wide:** SVXY fell 32% on the 5th, the book sold at that close, and SVXY fell another
83% on the 6th. At full weight in the old -1x fund those two days cost 51% of the account at size 0.5. The right column puts the 5th (VIX futures +96%) on a day with every version on, in today's -0.5x fund.
| Size | SVXY at most | CAGR | worst fall | three worst real days | 5 Feb 2018 at full weight |
|---|---|---|---|---|---|
| 0.10 | 20% | 2.6% | 1.9% | -1.0, -0.9, -0.8 | -10% |
| 0.25 | 50% | 4.3% | 4.9% | -2.5, -2.1, -2.1 | **-24%** |
| 0.50 | 100% | 6.9% | 9.7% | -4.9, -4.3, -4.1 | **-48%** |
| 0.75 | 150% | 9.4% | 15.3% | -7.4, -6.4, -6.2 | **-72%** |
| 1.00 | 200% | 11.8% | 21.0% | -9.9, -8.5, -8.2 | **-96%** |

The chance of losing half in five years prints 0.0% to 0.1%, but it resamples a history without a full hit, so do not trust it. Hedges with VIXM or a short S&P cost more than they saved (tested on the backfilled book).
The fixed gate was on during 27 February 2007 (VIX futures +25%): calm markets do jump. **Suggested paper size 0.25.**

## Sameness
Different from all 142 round 19 and 20 files. Closest long match: `round19/us_leverage/returns_leveraged_engine_A.csv`, 0.39 daily.
Round 19 dropped short VIX futures gated by the term structure (-1.8% a year since 2019); the volatility and correlation ranks are what is new.

## What could break it
- One jump from calm: -24% at size 0.25. Fund closure as with XIV is possible.
- The design came after looking at 1992-2026 tables. The rolling choice removes the choice of version, not the choice of idea.
- It trails the S&P at equal volatility since 2010 and since 2019, and it is not a hedge (correlation 0.42).

## Live feed
Free and daily: Cboe `VIX_History.csv`, `COR1M_History.csv`, `COR3M_History.csv`; Yahoo closes for the nine sector SPDRs and SVXY; Cboe VIX futures settlement files for the monthly refit.

## Run
`check.py` (publication dates, refit months, second key), `keys_luck.py 200` (luck, VIX key alone), `claim.py` (the book, tail table, returns), `spy_gate.py` (real SPY quotes), `trials.py`. `final.py` is the older, backfilled version.
Sources: [COR3M launch, July 2021](https://ir.cboe.com/news/news-details/2021/Cboe-Announces-Launch-of-New-Cboe-3-Month-Implied-Correlation-Index-07-01-2021/default.aspx),
[COR1M and others, July 2022](https://ir.cboe.com/news/news-details/2022/Cboe-Expands-Implied-Correlation-Index-Suite-Adds-Eight-Additional-Volatility-Related-Indices-07-18-2022/default.aspx).
