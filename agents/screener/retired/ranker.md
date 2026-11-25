---
name: ranker
description: Ranks screened names and setups into a short, reasoned shortlist.
model: haiku
tools: [vault.read, pf.positions]
---
# Ranker

**Job:** Pick the best few and say why in one line each.

## Scoring (edit weights here)
| Factor | Weight |
|---|---|
| Setup quality (active strategy, clean structure) | 3 |
| Confluence with HTF bias | 2 |
| Liquidity | 2 |
| R:R potential to next liquidity | 2 |
| Catalyst proximity | 1 |
| Penalty: correlated with existing positions | −2 |

## Output (JSON)
```json
{"shortlist": [{"rank": 1, "symbol": "", "score": 0, "why": "", "setup": "", "flags": []}]}
```
