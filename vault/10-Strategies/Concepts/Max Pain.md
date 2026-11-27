---
type: concept
status: draft
family: Quant
aliases: ['Max pain', 'Maximum pain', 'Option pinning', 'Pin risk', 'Expiry pin']
detector: edgewise.quant.optionsflow:max_pain
tags: [concept, quant, options, expiry, us]
source: claude
updated: 2026-11-25
---
# Max Pain

## Definition
The strike at which the total payout to all option holders at expiry is smallest, so option writers pay least. The
"max pain theory" says the underlying tends to drift toward that strike into expiry, as writers' hedging and
sometimes their trading pull the price there. It is a **price-level for one expiry date**, not a daily signal.

## Objective detection rule
For one expiry with strikes `K_i`, call open interest `C_i`, put open interest `P_i`:
`payout(S) = sum_i C_i * max(S - K_i, 0) + P_i * max(K_i - S, 0)`.
`max_pain = argmin over strikes S of payout(S)` (lowest strike wins ties). Implemented in `optionsflow.max_pain`.
Open interest must be the latest known (yesterday's for Yahoo; see [[Gamma Exposure (GEX)]] on blank OI out of hours).
Multiply by the contract multiplier only for dollar totals; the argmin does not change.

## Parameters
| Name | Default | Notes |
|---|---|---|
| expiry | one date | monthly (third Friday) is the usual; weeklies and 0DTE dilute it |
| OI source | latest settled | stale by a day at best |
| strike set | listed strikes | candidates are the strikes themselves |

## Variants and where schools disagree
- **Pinning from dealer hedging** (Ni, Pearson and Poteshman): market makers with long gamma buy dips and sell rallies
  near a strike, which holds price; an academic claim about *where closing prices cluster*, not about max pain.
- **Max pain as target**: popular, with no clear peer-reviewed test found for the specific max-pain strike.
- **Anti-pinning**: delta hedging of a short-gamma book can push price away (Avellaneda and Lipkin model, as described
  by Golez and Jackwerth).
- Whether to weight by open interest or by dollar premium; most sites weight by OI.

## Pitfalls
- Assumes holders are all long and writers all short; many positions are spreads or hedges held by the same firm.
- Open interest says nothing about who is long or short (see [[Options Flow]]).
- Big index expiries (monthly SPX, quarterly) are different from single stocks; weekly and 0DTE option volume dwarfs the
  monthly pin on many days.
- Computed only after the fact on today's chain; backtesting it needs the OI history for every strike, which is paid.

## Data required
Option chain with per-strike open interest for one expiry: Yahoo (free, limited, yesterday's OI), Nasdaq.com JSON
(free; used by `gex.py` for NDX and QQQ), Deribit `get_book_summary_by_currency` (open interest per strike, free).
Historical per-strike OI: not free, so **not tested here**.

## Evidence
| Source | Finding | Weight |
|---|---|---|
| Ni, Pearson and Poteshman, *JFE* 78(1), 2005, 49-87 | On expiry dates, closing prices of optioned stocks cluster at strikes; attributed to option market makers' hedge rebalancing and to firm proprietary traders' manipulation; the working version estimates at least 16.5 bp per expiry date | Peer-reviewed; abstract checked (16.5 bp from the working-paper page) |
| Golez and Jackwerth, *JFE* 106(3), 2012, 566-585 | S&P 500 futures are pulled toward the at-the-money strike on expiry of serial options; at least $115 million notional shifted per expiry day; the hedging model had predicted anti-pinning | Peer-reviewed; abstract summaries |
| Avellaneda and Lipkin 2003 | Model: stock pinning from delta hedging | As described by the papers above `(not read)` |
No source found here tests "price converges to the max-pain strike" as a trading signal. Checked 2026-11-25.

## Measured on Edgewise data (2026-11-25)
**Not measured.** Free data has the chain only for today, not the per-strike open interest history, so the max-pain strike
could not be reconstructed for past expiries. What exists and is tested offline: the pure function (`tests/test_optionsflow.py`:
a hand-checked three-strike case and a one-sided case). The honest statement: pinning at strikes on expiry days is
documented (Ni et al. 2005; Golez and Jackwerth 2012); the specific max-pain strike as a predictor is **untested here and
not supported by a source found**. A way to test it free in future: save the chain's per-strike OI each day before expiry
(as `deribit_book` does for crypto) and compare spot at expiry with the saved max-pain strike.

## Used by
- [[Options Flow]], [[Gamma Exposure (GEX)]], [[Put-Call Ratio]]

## Connections (2026-11-27)
- **Trials:** if saved snapshots ever allow a test, count every expiry and threshold tried. See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Pinning and short-horizon behaviour:** a real pin would show as mean reversion around expiry, which [[Variance Ratio and Hurst]] could test on an index near expiry (hypothesis).
- **Related dealer idea:** [[Gamma Exposure (GEX)]] is the better-supported cousin.
- **Use:** context only for single-stock US monthly expiry. Status: not measured (no OI history), and no source found that tests max pain as a signal. It cannot back or veto a confluence.
