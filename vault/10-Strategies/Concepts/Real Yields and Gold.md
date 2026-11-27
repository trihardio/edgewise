---
type: concept
status: draft
family: Quant
aliases: ['TIPS yield', 'Real rates', 'Gold and real yields', 'DFII10', 'Breakeven inflation']
detector: edgewise.quant.macro:change_days (on DFII10)
tags: [concept, quant, macro, rates, gold]
source: claude
updated: 2026-11-25
---
# Real Yields and Gold
## Definition
The real yield is the yield on inflation-protected Treasuries (TIPS): what the market pays after inflation. Gold pays
no interest, so a higher real yield raises the cost of holding it. The usual story is that gold falls when real
yields rise and rises when they fall. Breakeven inflation is the nominal 10-year yield minus the 10-year real yield
(`quant/rates.py` already shows both).
## Objective detection rule
- `real10 = DFII10` (FRED, 10-year constant maturity TIPS yield, lag 1 day via `macro.known_on`).
- `chg20 = real10 now - real10 28 calendar days earlier` (`macro.change_days(real10, 28)`, about 20 trading days).
- Rising real yield: `chg20 > 0`. Falling: `chg20 <= 0`.
- Decision at the close of day t, entry at the next open of the gold future, exit 28 calendar days after entry.
## Parameters
| Name | Default | Notes |
|---|---|---|
| Window | 28 calendar days | About 20 trading days |
| Threshold | 0 pp | A sign test; no value was tuned |
| Forward horizon | 28 calendar days | Set before looking |
| Gold series | Yahoo `GC=F` from 2008 | Earlier bars are unreliable, see Pitfalls |
## Variants and where schools disagree
Level of the real yield against its change. Real yield against gold priced in USD, or in real terms (gold divided by
CPI). Whether central bank buying has broken the relationship since 2022 (a sell-side view, see Evidence).
## Pitfalls
- The link is mostly contemporaneous. Real yields and gold move opposite on the same days. That does not make the
  last 20 days of real yield a forecast of the next 20 days of gold. Test the forward return, not the correlation.
- `GC=F` is a continuous front-month future: each roll is a jump that is not a trade. Yahoo `GC=F` has 25 to 45% flat
  bars (open = high = low = close) in 2001 to 2007, and 11 to 14% in 2010, 2018 and 2019. This note starts gold in 2008.
- TIPS yields start in 2003 (`DFII10` begins 2003-01-02).
- Real yields depend on the CPI index with a lag, but the market yield is quoted live. The FRED value is a market yield.
## Evidence
- Erb and Harvey (2013), "The Golden Dilemma", Financial Analysts Journal 69(4): 10-42. Checked against the NBER
  working paper (No. 18706) abstract and the RePEc record. They find that when the real price of gold was above average,
  later real gold returns were below average (mean reversion), and that the "gold is an inflation hedge" story is weak.
  I did not find their own gold against TIPS yield estimate in the abstract; any claim that they report one is (unverified).
- Secondary, vendor sources only (not peer reviewed, method not checked): RBC Wealth Management reports a gold to TIPS
  yield correlation of about 69% (1997 to 2004), 84% (2005 to 2021), then 3% (2022 to 2023) and 7% (since 2024); it
  blames central bank buying and geopolitical demand. PIMCO fits log real gold price to the 10-year real yield for
  2004 to 2025. Use these as a prompt to check, not as findings.
## Measured on Edgewise data (2026-11-25)
Script: `scripts/learn_fundamentals.py`. Gold `GC=F`, 2008-01 to 2026-11, non-overlapping 28-day samples. IS to
2021-02, OOS from 2021-04. Unconditional 28-day mean: +0.58% (55% up) IS, +1.26% (56% up) OOS.

| Signal | IS n (rising/not) | IS rising vs not | OOS n | OOS rising vs not | Verdict |
|---|---|---|---|---|---|
| 20-day real yield change > 0 | 71/101 | -0.28% vs +1.19% (diff -1.47 [-3.1, +0.1]); up 42% vs 64% | 38/35 | +0.99% vs +1.57% (-0.58 [-2.7, +1.6]); up 47% vs 66% | no edge detected |

Correlation of the 20-day real yield change with gold's return over the same past 28 days: -0.46 IS, -0.51 OOS (the
link is real). Correlation with gold's NEXT 28 days: -0.10 IS, -0.09 OOS (small, interval would cover 0 at these n).
The sign matches theory in both periods, which is a hint and not a result. The IS interval just touches zero, the OOS one
does not. Whole-note count: one cell tested for this hypothesis.
Regime today (snapshot 2026-11-25): 10-year real yield 2.79%, 20-day change +0.15 pp.
## Swing trader versus quarters
The contemporaneous link helps explain a gold move after it starts (a gold rally on falling real yields is
supported; a rally against rising real yields is running on something else, like safe-haven or central bank demand).
It did not give a usable lead for the next 4 weeks.
## Data required
FRED `DFII10`. Gold daily bars with real opens (Yahoo `GC=F` from 2008, or the Edgewise `COMEX:GC1!` loader).
## Used by
- Regime context for the gold desk bots. No strategy uses it.
- Related: [[Yield Curve]], [[Dollar and Emerging Markets]], [[Commodities]].

## Connections (2026-11-27)
- **A levels relation?** PIMCO's fit of log real gold to the real yield (cited above, vendor source) is a levels claim. Whether two trending levels are linked is a [[Cointegration and Pairs]] question, after checking each with [[Stationarity and Unit Roots]]. Neither was run here; Edgewise tested the forward 28-day return only.
- **A breaking link:** the vendor correlation that fell from 84% to near zero after 2022 is a regime change claim. See [[Regime Switching Models]] (hypothesis; vendor data, not verified).
- **Trials:** one cell tested. See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Use:** explains a gold move after it starts (rally against rising real yields = another driver) and cannot back a long. Measured: no edge in the next 28 days. Gold desk only; the futures roll jump applies.
