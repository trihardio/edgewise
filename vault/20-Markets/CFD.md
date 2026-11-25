---
type: market
status: draft
aliases: ['CFD', 'CFDs', 'Contract for Difference', 'XAUUSD CFD']
tags: [market, cfd, forex, commodities]
source: claude
updated: 2026-11-24
---
# CFD (contract for difference)

## What it is
A **CFD** is an agreement with a broker to settle the *difference* in an asset's price between when you open and when
you close. You never own the asset and nothing is delivered. Most retail forex, gold (XAUUSD), oil and index trading
outside the US is done through CFDs.
- **The broker quotes the price.** It usually tracks spot (XAUUSD, EURUSD) or a futures contract (many oil CFDs follow
  front-month futures and roll). It is the broker's price, not an exchange's.
- **The broker is your counterparty.** A market maker takes the other side itself; an STP/ECN broker passes the
  order on. Either way, who regulates the broker matters.
- **Costs:**
  - the spread (the main one);
  - a commission on some account types;
  - **overnight financing** ("swap"): charged or paid for each night a position stays open past the daily rollover
    (17:00 New York for FX). For FX it reflects the interest-rate gap between the two currencies; for gold and oil it is a
    benchmark rate plus the broker's markup. The amounts vary by broker; check yours.
- **Leverage and margin:** a small deposit controls a large position, so losses can exceed what a no-leverage trade
  would risk.

## Rules in the places that matter
- **EU retail (ESMA, 2018, renewed since):**
  - leverage caps of 30:1 on major FX pairs; 20:1 on non-major pairs, gold and major indices; 10:1 on other
    commodities and non-major indices; 5:1 on single stocks; 2:1 on crypto;
  - a margin close-out per account, and negative balance protection (you cannot lose more than the account);
  - ESMA cited regulators' data showing 74–89% of retail CFD accounts lose money
    ([ESMA final measures](https://www.esma.europa.eu/press-news/esma-news/esma-adopts-final-product-intervention-measures-cfds-and-binary-options)).
- **Indonesia:** since 10 January 2025, oversight is split:
  - derivatives on FX and money-market instruments go to Bank Indonesia;
  - derivatives on securities go to OJK;
  - commodity derivatives such as gold and oil stay with Bappebti;
  - crypto goes to OJK (POJK 27/2024).
  ([OJK joint press release](https://ojk.go.id/en/berita-dan-kegiatan/siaran-pers/Pages/Bappebti-Transfers-Regulation-and-Supervision-Duties-on-Digital-Financial-Assets-Crypto-Assets-and-Derivatives-to-OJK-BI.aspx);
  the exact BI regulation numbers differ between secondary sources: (unverified). Check the broker's licence against
  the regulator's own list.
- **US:** retail CFDs are not offered to US residents (general knowledge, not re-checked today).

## CFD price vs what Edgewise charts
Edgewise's gold is **COMEX gold futures** (`COMEX:GC1!`, Yahoo GC=F), because Yahoo has no spot XAU/USD (see
[[Commodities]]). A XAUUSD CFD quotes **spot**. The two differ by the futures basis, which comes from the cost of carry
and shrinks as the contract nears expiry.

**Measured (2026-11-24):** futures minus a spot proxy (Binance's XAUUSDT perpetual, which tracks a spot gold index), on
hourly closes from 2026-09-22 to 2026-11-23 (1,027 hours):

| | USD | Share of price |
|---|---|---|
| median | +7.63 | 0.19% |
| 10th–90th percentile | −3.79 to +27.57 | |
| latest | −9.06 | |

The basis fell from about +$35 to below zero as the front contract aged. The perpetual carries its own funding premium,
so negative readings are partly that, not spot. Jumps are gaps in the data.

![[assets/concepts/gold-futures-vs-spot.png]]

**In practice:** when you trade a XAUUSD CFD off levels drawn on `COMEX:GC1!`, shift them by the current basis. Or
chart `BINANCE:XAUUSDT.P` / `BYBIT:XAUUSDT.P`: they track spot and trade 24/7, but they are crypto-exchange perpetuals
with funding, not your broker's quote. Forex CFDs track spot pairs, which is what Edgewise's `FX:` symbols are, so there
the levels carry over directly (spreads aside).

## Edgewise rules for CFD trades
- Live order execution is off; Edgewise plans and tracks, it never sends an order.
- Size every trade by `config/risk.yaml → risk_per_trade_pct` (risk at the stop), whatever leverage the broker
  allows. `max_leverage_forex` and `max_leverage_commodity` are 1 (PLACEHOLDER) until Rassam decides otherwise.
- A CFD trade plan states the leverage used and the overnight financing if the trade can be held past the rollover.
- Backtests on CFD instruments must include the spread and the overnight financing.

Related: [[Forex]] · [[Commodities]] · [[Data Sources]] · [[Portfolio Rules]]
