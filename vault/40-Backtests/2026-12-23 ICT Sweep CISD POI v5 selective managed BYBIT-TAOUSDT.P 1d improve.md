---
type: improve
strategy: ICT Sweep CISD POI v5 selective managed
spec: strategies/ict-sweep-cisd-poi-v5.yaml
symbol: BYBIT:TAOUSDT.P
timeframe: 1d
date: 2026-12-23
verdict: no result
tags: [backtest, improve]
---
# Improve: ICT Sweep CISD POI v5 selective managed · BYBIT:TAOUSDT.P · 1d

**Verdict: no result.** Search ran on the first 70% of bars only; everything below the search table is judged on data the search never saw.

No combo had enough in-sample trades.

## Search (in-sample)

| Rank | Params | IS expectancy (R) | Plateau (R) | IS trades |
|---|---|---|---|---|
| 1 | `{'sweep_lb': 6, 'cisd_lb': 3, 'min_score': 2, 'rr': 1.5}` | – | – | 4 |
| 2 | `{'sweep_lb': 6, 'cisd_lb': 3, 'min_score': 2, 'rr': 2.5}` | – | – | 4 |
| 3 | `{'sweep_lb': 6, 'cisd_lb': 3, 'min_score': 2, 'rr': 3.5}` | – | – | 4 |
| 4 | `{'sweep_lb': 6, 'cisd_lb': 3, 'min_score': 3, 'rr': 1.5}` | – | – | 0 |
| 5 | `{'sweep_lb': 6, 'cisd_lb': 3, 'min_score': 3, 'rr': 2.5}` | – | – | 0 |
| 6 | `{'sweep_lb': 6, 'cisd_lb': 3, 'min_score': 3, 'rr': 3.5}` | – | – | 0 |
| 7 | `{'sweep_lb': 6, 'cisd_lb': 3, 'min_score': 4, 'rr': 1.5}` | – | – | 0 |
| 8 | `{'sweep_lb': 6, 'cisd_lb': 3, 'min_score': 4, 'rr': 2.5}` | – | – | 0 |

Costs: market fees and slippage from config/markets.yaml. Crypto funding is not modelled: shorts on perpetuals look slightly better here than they would trade.

