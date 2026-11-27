---
type: concept
status: draft
family: Quant
aliases: ['Net liquidity', 'Fed balance sheet', 'TGA', 'Reverse repo', 'Credit spread', 'High-yield OAS', 'Baa spread']
detector: edgewise.quant.macro:net_liquidity, expanding_top, change_days
tags: [concept, quant, macro, liquidity, credit]
source: claude
updated: 2026-11-25
---
# Liquidity and Credit
## Definition
Two ideas.
**Net liquidity** is a practitioner formula: Fed total assets (`WALCL`) minus the Treasury General Account (`WTREGEN`)
minus overnight reverse repo (`RRPONTSYD`). The Fed's assets add reserves. The Treasury's cash at the Fed and the
reverse repo facility absorb them. The claim is that rising net liquidity lifts risk assets.
**Credit spread** is the extra yield corporate bonds pay over Treasuries. It widens when investors fear defaults or
funding stress and narrows when they are relaxed. High-yield OAS (`BAMLH0A0HYM2`) is the standard stress gauge.
## Objective detection rule
All series through `macro.known_on` with the lag in `macro.LAG_DAYS`.
- `net_liq_bn = (WALCL - WTREGEN) / 1000 - RRPONTSYD` (WALCL and WTREGEN are millions of dollars, RRP is billions;
  RRP counted as 0 before its series starts). Lags: WALCL and WTREGEN 2 days (Wednesday level, out Thursday), RRP 1 day.
- Liquidity rising: `net_liq_bn - net_liq_bn 91 days earlier > 0` (13 weeks).
- Spread widening: 28-day change in the spread above a threshold. For a live flag use `macro.expanding_top(change, 0.8)`
  (top quintile of its own history to date). For a test, the threshold is the IS 80th percentile.
## Parameters
| Name | Default | Notes |
|---|---|---|
| Liquidity window | 91 days | 13 weeks, from the brief |
| Spread window | 28 days | About 20 trading days |
| Widening quantile | 0.8 | Cut from IS only: +0.110 pp on the Baa spread |
| Horizon | 28 days | |
## Variants and where schools disagree
Net liquidity with or without the repo facility, and with or without the Fed's foreign repo lines. Some desks add bank
reserves directly. Investment-grade spread against high-yield spread against the Gilchrist and Zakrajsek excess bond
premium (credit spread after removing expected default). No consensus on lag between liquidity and prices.
## Pitfalls
- **Free HY OAS history is short.** FRED serves `BAMLH0A0HYM2` only from 2023-11-27 (793 rows when fetched). A 1986 to
  2026 test is impossible on it. The test below uses `BAA10Y` (Moody's Baa corporate yield minus the 10-year Treasury, from
  1986-01-02). Baa is investment grade, so it is a milder gauge than HY OAS. The two are different series.
- Net liquidity is not a published theory. It mixes a Wednesday level and (by FRED series title, from memory, not
  checked) a weekly average, and the TGA moves with tax dates and debt ceiling episodes.
- RRP was near zero before 2021, so the formula is basically Fed assets minus TGA for most of the sample.
- Weekly Fed data are known on Thursday. A signal dated Wednesday traded Wednesday uses information not yet public.
- Spread widening and stock drops are the same event in time, so a contemporaneous link says nothing about the future.
## Evidence
- Krishnamurthy and Vissing-Jorgensen (2011), "The Effects of Quantitative Easing on Interest Rates: Channels and
  Implications for Policy", Brookings Papers on Economic Activity, Fall 2011 (42(2): 215-287). Central bank asset purchases
  work through several channels (signaling, demand for long-term safe assets, inflation, and in QE1 mortgage prepayment
  and default risk) and move different assets differently. It is about interest rates, not equity returns.
  Checked against the Brookings, NBER (No. 17555) and RePEc listings.
- Gilchrist and Zakrajsek (2012), "Credit Spreads and Business Cycle Fluctuations", American Economic Review
  102(4): 1692-1720. Most of the forecasting power of credit spreads comes from the excess bond premium. A rise in it
  reflects less risk-bearing capacity in finance and is followed by lower output and asset prices. Checked against the
  RePEc and NBER (No. 17021) records.
- No peer-reviewed paper found for the net liquidity formula itself. Treat it as a hypothesis (unverified).
## Measured on Edgewise data (2026-11-25)
Script: `scripts/learn_fundamentals.py`. 28-day non-overlapping samples. n is signal/not.

| Signal -> asset | IS n | IS sig vs not | OOS n | OOS sig vs not | Reading |
|---|---|---|---|---|---|
| Net liquidity 13w change > 0 -> QQQ (from 2003) | 156/59 | +0.73% vs +1.89% (diff -1.16 [-2.6, +0.3]) | 49/43 | +2.72% vs +0.33% (+2.39 [-0.1, +4.9]) | sign flipped, no edge |
| Net liquidity 13w change > 0 -> BTC (from 2014) | 51/60 | +9.50% vs +3.48% (+6.02 [-3.1, +15.3]) | 25/22 | +5.57% vs -0.91% (+6.48 [-0.6, +13.4]) | same sign both, intervals cover 0: inconclusive |
| Baa-10y spread 28d change > +0.110 pp (IS q80) -> S&P 500 (from 1986-03) | 71/300 | +1.34% vs +0.52% (+0.82 [-0.5, +2.1]) | 25/134 | +2.69% vs +0.53% (+2.16 [-0.4, +4.7]) | positive both, intervals cover 0: inconclusive |

Unconditional 28-day mean: QQQ +1.05% IS, +1.60% OOS; BTC +6.24% IS, +2.54% OOS; S&P 500 +0.68% IS, +0.87% OOS.
Correlation of the 13-week liquidity change with the NEXT 28-day return: QQQ -0.13 IS, +0.25 OOS; BTC +0.06 IS, +0.28 OOS.
The OOS values are higher than IS, so OOS is not a clean confirmation of anything. The BTC IS sample is mostly bull
market. The script's rule labels the BTC and spread rows "no edge detected (both CIs cover 0)". With intervals this wide,
"inconclusive, underpowered" is the more honest reading.
The spread result is the opposite of the headline story: after spreads widened sharply, S&P 500 returns were higher on
average (a rebound), not lower, in both periods. It is not significant. It does not support a "spread widening means
sell" rule. Whole-note count: three cells.
Regime today (snapshot 2026-11-25): net liquidity about 5,825 bn dollars, up about 33 bn over 13 weeks; Baa spread 1.59 pp,
up 0.14 pp over 20 days (above the +0.110 pp cut, so flagged widening); HY OAS about 3.7%.
## Swing trader versus quarters
Spread widening can mark stress that lasts weeks, but the data here say prices often rebound after it, so it is a
warning about volatility and a context flag, not a direction. Net liquidity moves slowly; as a 4-week signal it was
not reliable. Over quarters, credit conditions are a better business-cycle gauge (Gilchrist and Zakrajsek).
## Data required
FRED `WALCL`, `WTREGEN`, `RRPONTSYD`, `BAA10Y`, `BAMLH0A0HYM2` (last 3 years only).
## Used by
- Regime context for the desk bots (`macro.snapshot`). No strategy uses it.
- Related: [[Yield Curve]], [[Dollar and Emerging Markets]], [[Crypto]], [[VIX]].

## Connections (2026-11-27)
- **Different meaning of liquidity:** this note is about money supply and credit stress for the whole market. Stock-level trading cost is [[Amihud Illiquidity]]. Do not mix them in one confluence.
- **Levels vs changes:** net liquidity is a trending level, so the rule uses a 13-week change. A regression on levels would risk a spurious fit. See [[Stationarity and Unit Roots]].
- **Regimes:** "widening" and "rising" are hand-made states. [[Regime Switching Models]] estimate them from data (hypothesis).
- **Trials and overlap:** 28-day samples do not overlap, and only three cells were tested. See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Use:** weather for QQQ, BTC and S&P views (the cells tested), not for IDX. Measured: inconclusive, underpowered, and the spread result ran opposite to the headline story. It cannot back an entry. A stress flag can raise caution on size.
