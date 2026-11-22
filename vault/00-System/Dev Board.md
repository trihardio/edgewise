---
kanban-plugin: basic
type: system
tags: [system, dev]
---

## Inbox

- [ ] Order blocks + breakers detector (definition per [[ICT]] note)
- [ ] Volume-profile VAH/VAL (POC exists)
- [ ] True delta/CVD from crypto trade data
- [ ] Hurst / half-life / cointegration for pairs


## Next

- [ ] Phase 1: data layer hardening (cache to parquet, data-quality checks, IDX corporate actions)
- [ ] Walk-forward + Monte Carlo in the backtest report
- [ ] Parameter sweep for YAML strategies (grid over `params:` with plateau check)
- [ ] First real strategy from Rassam via /new-strategy


## Doing



## Done

- [x] Scaffold: agents (9 bots / 39 subagents / 5 workflows), vault, configs
- [x] Agent Map (Mermaid) + n8n-style Agent Canvas
- [x] Strategy DSL (85 functions, causality-tested) + native engine + backtesting.py adapter
- [x] IS/OOS/2×-cost report with gates → vault
- [x] Claude-subscription runtime (`make agent`) + Claude Code skills + dev mode


## Parked

- [ ] Live execution (off by design, D-005)


%% kanban:settings
```
{"kanban-plugin":"basic"}
```
%%
