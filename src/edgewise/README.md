# `edgewise` package (Phase 0: empty modules)

| Module | Responsibility | Tools it will implement (`config/tools.yaml`) |
|---|---|---|
| `core/` | Load + validate agents/workflows/tools (`registry.py`), run them (`runtime.py`), log runs | n/a |
| `data/` | One interface over all providers; symbol routing by prefix; parquet cache | `data.*`, `news.*`, `filings.*`, `onchain.*` |
| `ta/` | Pure, tested detectors: indicators, swings/structure, FVG/OB/liquidity, sessions, volume profile, orderflow | `ta.*` |
| `strategies/` | `backtesting.py` Strategy subclasses by family; each links to its vault spec | n/a |
| `backtest/` | Engine adapter (fees, slippage, lots), optimisation, walk-forward, Monte Carlo, vault reports | `bt.*` |
| `forwardtest/` | Paper broker (`broker.py`), the setup behind each trade (`setups.py`), the daily and weekly forward-test brief (`brief.py`) | `fwd.*`, `pf.paper` |
| `screener/` | Runs `config/screens.yaml` presets | `screen.*` |
| `portfolio/` | Positions (CSV first), metrics, journal, sizing, risk checks against `config/risk.yaml` | `pf.*`, `risk.*` |
| `integrations/tradingview/` | Webhook receiver for TradingView alerts, Pine Script export | `tv.*` |
| `vault/` | Read/write/search the Obsidian vault safely (templates, frontmatter, wikilinks) | `vault.*` |
| `api/` | FastAPI app the UI talks to | n/a |

Rule: detectors in `ta/` are written once and shared. ICT and SMC call the same FVG/OB/structure code.
