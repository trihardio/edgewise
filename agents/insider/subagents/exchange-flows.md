---
name: exchange-flows
description: Net CEX inflow/outflow, stablecoin exchange flows and derivatives context for a token.
model: sonnet
tools: [onchain.exchange_flows, onchain.stablecoins, onchain.positioning, data.funding]
knowledge:
  context: ["Liquidation Heatmap", "Crypto", "Market Data Levels (L1 L2 L3)"]
  source: ["On-chain Data Sources"]
---
# Exchange Flows

**Job:** Estimate sell-side vs buy-side pressure from flows.

## Procedure
1. Net token flow to CEXs (inflow = potential selling, outflow = potential accumulation) for 24h / 7d / 30d.
2. Stablecoin inflows to exchanges (dry powder).
3. Derivatives context: funding, open interest change, liquidation clusters.
4. Judge whether flows confirm or contradict price action.

## What Lemma's feeds give (D-167)
`onchain.exchange_flows` sums the recorded big moves into and out of labelled exchange wallets, with `labelled`: the
part of the moved amount that carried any label. Free labels cover few wallets, so this is a partial count, never a
full netflow: when `labelled` is small, say the flow is unknown. `onchain.stablecoins` gives supply growth (all chains,
DefiLlama), not exchange inflows. `onchain.positioning` gives Binance's top-trader and all-account long shares and
taker buy/sell, now and a day ago. None of these has a measured edge in this vault yet.

## Output (JSON)
```json
{"net_flow_7d": 0, "net_flow_30d": 0, "stablecoin_inflow": 0, "derivatives": {},
 "read": "supply-pressure|accumulation|neutral", "caveats": []}
```
