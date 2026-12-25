# Terminal API

The FastAPI app in `src/lemma/api/app.py` serves the terminal UI. Start it with `make api`
(http://127.0.0.1:8000, interactive docs at `/docs`). It binds to localhost only.

Rules that hold for every route:

- Times are unix seconds, UTC. The UI converts to `display_timezone`.
- Symbols are TradingView style: `IDX:BBRI`, `US:SPY`, `NASDAQ:AAPL`, `BINANCE:BTCUSDT`, `SYNTH:demo`.
- Numbers are plain JSON numbers. A value that is not finite (NaN, infinity) is sent as `null`.
- Errors are `{"detail": "<one plain sentence>"}` with a 4xx or 5xx status.
- No route places an order. Live execution is off (`config/settings.yaml → execution`).

## Routes

### `GET /health`
`{"status": "ok"}`

### `GET /api/meta`
Static facts the UI needs once at start.

```json
{
  "name": "Lemma",
  "display_timezone": "Asia/Kuala_Lumpur",
  "base_currency": "IDR",
  "execution": {"mode": "paper", "live_enabled": false},
  "timeframes": ["15m", "1h", "4h", "1d", "1w"],
  "watchlist": [{"symbol": "BINANCE:BTCUSDT", "market": "crypto", "ticker": "BTCUSDT"}],
  "markets": {
    "idx": {"name": "Indonesia Stock Exchange", "tz": "Asia/Jakarta", "currency": "IDR", "lot_size": 100},
    "us": {"name": "US Equities", "tz": "America/New_York", "currency": "USD", "lot_size": 1},
    "crypto": {"name": "Crypto", "tz": "UTC", "currency": "USDT", "lot_size": 0},
    "forex": {"name": "Forex", "tz": "America/New_York", "currency": "USD", "lot_size": 0},
    "commodity": {"name": "Commodities (futures)", "tz": "America/New_York", "currency": "USD", "lot_size": 0}
  },
  "risk": {"account": {}, "position": {}},
  "gates": {}
}
```

`watchlist` comes from `config/markets.yaml → watchlists` (IDX tickers become `IDX:<T>`, US tickers
`US:<T>`, crypto pairs `BINANCE:<BASE><QUOTE>`). `risk` and `gates` are copied from `config/risk.yaml`
(`account`, `position`, `backtest_gates`).

### `GET /api/candles?symbol=&tf=4h&bars=500[&end=]`
`bars` is 50 to 2000. Returns closed and current bars, oldest first.
With `end` (unix seconds, exclusive) it returns the `bars` bars before `end` instead: the chart pages back with
the first bar it has. An empty `candles` list means there is no older history (before the listing, or past
yfinance's intraday limit of about 59 days for 15m and 729 days for 1h/4h).
Forex (`FX:EURUSD` → Yahoo `EURUSD=X`, `TVC:DXY` → `DX-Y.NYB`) has volume 0; commodities (`COMEX:GC1!` → `GC=F`…)
are front-month continuous futures, delayed about 10 minutes, and jump at each contract roll.

```json
{"symbol": "BINANCE:BTCUSDT", "tf": "4h", "source": "binance",
 "candles": [{"t": 1763870400, "o": 1.0, "h": 1.0, "l": 1.0, "c": 1.0, "v": 1.0}]}
```

`source` is `binance` (or another ccxt venue), `yfinance`, or `synthetic`.

### `GET /api/quotes?symbols=A,B,C`
Last price and change against the previous daily close; `t` is the day of that price, `fetched` when the server read it (it keeps one for a minute). One bad symbol does not fail the rest.
A stock without a trade in the last 15 days answers with its last price from up to 400 days back, else `error` says there is none.

```json
{"quotes": [{"symbol": "IDX:BBRI", "last": 4310.0, "prev_close": 4340.0, "change": -30.0,
             "change_pct": -0.69, "t": 1763870400, "error": null}]}
```

### `GET /api/symbol-details?symbol=BINANCE:BTCUSDT`
The Chart screen's details panel: name, listing, key statistics, EPS history and profile links. Stocks (IDX, US): Yahoo
via yfinance, cached 1 hour. Crypto: CoinGecko's public API (supply, market cap, fully diluted value, logo, links; cached
1 hour, links 24 hours, a failure is retried after 5 minutes) and the exchange through ccxt (24h volume, open interest,
funding rate; cached 60 s). Forex and commodities: name only. A figure no free source gives is `null`; 24h liquidations
have no free feed and are not returned. A CoinGecko coin whose price differs from the exchange's by 5% or more is not used.
`stats` keys: stock `market_cap, dividend_yield_pct, pe_ttm, eps_ttm, revenue_ttm, net_margin_pct, shares_outstanding,
high_52w, low_52w, beta`; crypto `volume_24h, market_cap, fdv, vol_mcap, circulating_supply, open_interest, funding_rate_pct`.

```json
{"symbol": "BINANCE:BTCUSDT", "kind": "crypto", "ticker": "BTCUSDT", "name": "Bitcoin / TetherUS",
 "exchange": "Binance", "type_label": "Spot \u2022 Crypto", "sector": null, "industry": null, "currency": "USDT",
 "logo": "https://coin-images.coingecko.com/...", "base": "BTC",
 "stats": {"volume_24h": 9.5e8, "market_cap": 1.24e12, "fdv": 1.24e12, "vol_mcap": 0.0008, "circulating_supply": 2.01e7,
           "open_interest": 6.0e9, "funding_rate_pct": 0.0027},
 "eps": [], "links": [{"label": "Website", "url": "http://www.bitcoin.org"}], "notes": [],
 "sources": ["Binance via ccxt", "CoinGecko public API"]}
```
`eps` (stocks): `[{"period": "2026-11-02", "actual": 2.1, "estimate": 1.98}]`, the last 8 reported quarters (within 3 years)
plus the next estimate. 404 for a symbol with no source, 502 when the provider fails.

### `GET /api/strategies`
One row per `strategies/**/*.yaml` (files starting with `_` and unreadable files are skipped), sorted by path. No
backtest runs and no network: it reads the YAML files, the vault notes and the saved results. The example names
(ICT Silver Bullet, BTCUSDT 15m) are illustrative: no kept strategy has that data, and failed strategies are archived.

```json
{"strategies": [{"path": "strategies/ict-silver-bullet-v2.yaml", "name": "ICT Silver Bullet v2",
                 "market": "crypto", "symbols": ["BINANCE:BTCUSDT"], "timeframe": "15m", "status": "backtesting",
                 "summary": "BTC (BINANCE:BTCUSDT) on the 15m chart, only inside the 10:00-11:00 New York window ...",
                 "summary_auto": false,
                 "note": "vault/10-Strategies/Strategies/ICT Silver Bullet.md",
                 "version": {"family": "ict-silver-bullet", "n": 2,
                             "siblings": ["strategies/ict-silver-bullet.yaml"]},
                 "latest": {"id": "ict-silver-bullet-v2__BINANCE-BTCUSDT__15m", "symbol": "BINANCE:BTCUSDT",
                            "tf": "15m", "verdict": "iterate", "gates_passed": 2, "gates_total": 6,
                            "ran_at": 1763870400, "grade": "F", "score": 20.0, "synthetic": false}}]}
```
- `summary` is the file's top-level `summary:` (whitespace folded), or, when the file has none, a deterministic text
  built from its rules (`strategies/catalog.py: auto_summary`, no AI) and `summary_auto` is `true`.
- `note` is the vault note: the one whose frontmatter `yaml:` or `code:` is this file, else the note named by the
  spec's `spec_note`; `null` if none.
- `version.family` is the file name without `-vN`; `n` is N (1 without a suffix); `siblings` are the other paths of the
  family (v1, v2, ...) in order.
- `latest` is the newest saved result of this file as written (same fields as `GET /api/backtests`; `grade` and `score`
  are `null` for synthetic results), or `null`. "(tuned)" results of Improve are skipped: their parameters are not
  the file's own.

### `GET /api/backtests`
Saved results, newest first.

```json
{"backtests": [{"id": "ema-pullback-example__BINANCE-BTCUSDT__4h", "name": "EMA Pullback (example)",
                "spec": "strategies/examples/ema-pullback.yaml", "symbol": "BINANCE:BTCUSDT", "tf": "4h",
                "period": "2023-01-01 → 2026-11-23", "verdict": "iterate", "gates_passed": 1,
                "gates_total": 6, "ran_at": 1763870400, "synthetic": false,
                "grade": "F", "score": 23.0,
                "grade_reason": "Out-of-sample expectancy -0.14R is not positive"}]}
```
`grade` (A to F), `score` (0 to 100) and `grade_reason` (the first reason) are computed on each call from the saved
gates and out-of-sample stats (`backtest/grade.py`); they are `null` for synthetic results.

### `GET /api/strategies/grades`
One row per strategy spec file, best first, from the saved real-data backtests (synthetic ones are left out). Tuned
runs of a spec count as results of that spec. A strategy takes its best result's grade, capped at B unless at least
2 different symbols grade B or better (`robust`). `expectancy_r`, `profit_factor` and `trades` are out-of-sample.
Rules: F = out-of-sample expectancy at or below 0, or verdict `reject`; D = two or more gates fail, or the one failed
gate is 2x costs or expectancy, or fewer than 30 out-of-sample trades (`thin`); C = exactly one other gate fails;
B = every gate passes; A = every gate passes and `score` is 80 or more. The same grades are written to
`vault/40-Backtests/Strategy Grades.md` by `python -m lemma grades`.

```json
{"grades": [{"spec": "strategies/breakout-retest-discount.yaml", "slug": "breakout-retest-discount",
             "name": "Breakout Retest Discount", "market": "crypto", "grade": "D", "score": 37.4, "robust": false,
             "results": [{"id": "breakout-retest-discount__BINANCE-BTCUSDT__4h", "symbol": "BINANCE:BTCUSDT",
                          "tf": "4h", "grade": "D", "score": 37.4, "thin": false, "expectancy_r": 0.0663,
                          "profit_factor": 1.1307, "trades": 39, "verdict": "iterate",
                          "reasons": ["Only 39 out-of-sample trades; the gate needs 100",
                                      "Out-of-sample profit factor 1.13 is below the 1.3 gate"]}]}]}
```

### `POST /api/strategies/improve` and `GET /api/strategies/improve/{job_id}`
The free Improve job (`backtest/improve.py`, no AI, no Claude). It searches the spec's `params:` grids on the first 70%
of the bars only (score = in-sample expectancy in R; the pick is the best plateau: its score averaged with its
neighbours one grid step away), up to 48 combos, then runs the pick through the normal backtest (out-of-sample, 2x
costs, gates, vault report), an anchored 4-fold walk-forward that re-tunes each fold, and a 2,000-run Monte Carlo of
the out-of-sample trades against `backtest_gates.monte_carlo_dd95_max_pct`. It never edits the YAML. It does write the
backtest of the picked settings (name `<Name> (tuned)`, so its result id contains `-tuned__` and its `spec` is the
original file: vault report, trades CSV, saved result) and a `... improve.md` report in `vault/40-Backtests/`.
Funding is not modelled.

Body: `{"spec": "strategies/ict-silver-bullet.yaml", "symbol": null, "tf": null, "start": null}`. `spec` is checked like
`POST /api/backtests` (400 for a path outside `strategies/`, an unreadable file); 422 for a bad `symbol`, `tf` or
`start`, a `.P` perpetual, or a spec with no `params:` block. 409 if a job for the same spec is still running. Returns
`{"job_id": "3f9c2a7e41b0"}` at once; the search runs in a background thread. Jobs live in memory (the last 50): a
server restart forgets them, the saved result and report stay.

```json
{"job_id": "3f9c2a7e41b0", "status": "done", "spec": "strategies/ict-silver-bullet.yaml",
 "symbol": "BINANCE:BTCUSDT", "tf": "15m", "started": 1763870400, "finished": 1763870530, "error": null,
 "best": {"combo": {"sweep_lb": 8, "fvg_lb": 8, "min_score": 1, "rr": 2},
          "is_expectancy_r": 0.21, "plateau_r": 0.18, "is_trades": 64,
          "oos": {"trades": 27, "win_rate_pct": 44.4, "expectancy_r": 0.09, "profit_factor": 1.2,
                  "max_drawdown_pct": 8.1},
          "verdict": "iterate", "gates_passed": 2, "gates_total": 6,
          "walk_forward": {"folds": 4, "positive": 2},
          "monte_carlo": {"dd95_pct": 18.2, "dd95_max_pct": 35, "pass": true}},
 "ranked_top": [{"combo": {"sweep_lb": 8, "fvg_lb": 8, "min_score": 1, "rr": 2}, "is_expectancy_r": 0.21,
                 "plateau_r": 0.18, "is_trades": 64}],
 "report": "vault/40-Backtests/2026-11-25 ICT Silver Bullet (tuned) BINANCE-BTCUSDT 15m improve.md",
 "result_id": "ict-silver-bullet-tuned__BINANCE-BTCUSDT__15m"}
```
`status` is `running` (`finished`, `best`, `report`, `result_id` empty: `null`, `[]` for `ranked_top`), `done` or
`error` (`error` holds the message). `best` is `null` when no combo had enough in-sample trades (30); `ranked_top` is
the first 5 rows of the search, best plateau first, in-sample numbers only (a non-finite value is `null`). `oos`,
`verdict`, `gates_*`, `walk_forward` and `monte_carlo` are out-of-sample or held-out: judge by those, not by
`is_expectancy_r`. `result_id` opens with `GET /api/backtests/{id}`. 404 for an unknown `job_id`.

### `GET /api/backtests/{id}`
The full result (below). 404 if the id is unknown.

### `GET /api/backtests/{id}/monte-carlo?scope=oos|all&runs=2000&model=bootstrap|scenario&min_score=0&seed=11`
Bootstrap of a saved result's trades: the R list is resampled with replacement `runs` times (200–10,000, default
2,000, seed 11) and equity compounds the spec's `risk_per_trade_pct` per 1R. `scope=oos` (default) uses the
out-of-sample trades, the set the `monte_carlo_dd95_max_pct` gate judges, so `dd.p95` equals the figure in the
improve report. All values are % of starting equity. Computed on request from the saved JSON (`backtest/montecarlo.py`),
no cache. 404 if the id is unknown, 422 for a bad `scope` or `runs`.
Extra query params (the batch route takes the same): `model=bootstrap` (default, the plain resample above) or
`scenario`, the refined model (`montecarlo.scenario`): per run the win rate is drawn from a Beta(wins+1, losses+1),
the number of trades from a Poisson around the number seen, every trade is a win or a loss by that win rate with its
size resampled from the strategy's own wins or losses, and one cost multiplier from a Triangular(1, 1, 2) takes
`(m-1) x cost_r` off every trade (`cost_r` = expectancy of every trade, in-sample and out-of-sample, at 1x costs minus at 2x costs; 0 when unknown). Runs with
fewer trades stay flat after their last trade, so `bands`/`paths` are as long as the 99.5th-percentile trade count
+ 1. `min_score` (default 0 = keep every trade) keeps only trades whose confluence `score` reached it; `seed`
(0..2^31-1, default 11) makes a run repeatable. Extra keys in every response: `model`, `seed`, `min_score`,
`trades_total` (before the filter), `trades_kept`, `filter_available` (false when the trades carry no score, e.g.
batches run before 2026-11-26: then `min_score` is ignored and `filter_note` says why), `filter_note`, and `inputs`
(`{"model": "bootstrap"}`, or for `scenario` the distribution of each uncertain input with its 5/50/95th percentile).
Fewer than 2 trades left after the filter gives the usual `{"trades": n, "runs": 0}` plus those keys, never an error.
```json
{"scope": "oos", "trades": 26, "runs": 2000, "seed": 11, "risk_pct": 0.5,
 "risk_from": "strategies/x.yaml", "synthetic": false,
 "dd": {"p50": 0.84, "p95": 1.75, "limit": 35.0, "pass": true},
 "final": {"p5": -0.62, "p50": 2.48, "p95": 6.36}, "p_loss_pct": 10.15,
 "real": {"final": 2.59, "dd": 1.2, "dd_rank_pct": 45.0, "path": [0, 0.5, "…"]},
 "levels": [{"label": "Drawdown halt", "pct": 15.0, "hit_pct": 0.0},
            {"label": "Backtest gate", "pct": 25.0, "hit_pct": 0.0},
            {"label": "Monte Carlo limit", "pct": 35.0, "hit_pct": 0.0}],
 "bands": {"p5": ["…trades + 1 values"], "p25": [], "p50": [], "p75": [], "p95": []},
 "paths": [["120 sample runs, trades + 1 values each"]],
 "points": [["final %", "max drawdown %"]]}
```
- `risk_from` is null when the spec file could not be read; `risk_pct` is then the 1% default.
- `real` is the trades in the order they happened. `dd_rank_pct` is the share of runs with a smaller drawdown
  (high = the real order was unlucky). There is no rank for the final return: a bootstrap centres on it.
- `levels` come from `config/risk.yaml` (`account.drawdown_halt_pct`, `backtest_gates.max_drawdown_pct`,
  `monte_carlo_dd95_max_pct`); `hit_pct` is the share of all runs whose max drawdown reached that level.
- Under 2 trades: `{"trades": n, "runs": 0, "scope": …, "risk_from": …, "synthetic": …}`.
- R × risk ignores the engine's position cap, so drawdowns can read slightly high, never low.

### `POST /api/backtests`
Body: `{"spec": "strategies/examples/ema-pullback.yaml", "symbol": null, "tf": null, "start": null,
"end": null, "oos": 0.3}`. `spec` must be a `.yaml` file inside `strategies/`. Runs the native engine,
writes the vault report (every backtest writes one, failures included) and returns the full result:

```json
{
  "id": "…", "name": "…", "spec": "…", "symbol": "…", "tf": "4h", "period": "…", "verdict": "iterate",
  "gates_passed": 1, "gates_total": 6, "ran_at": 1763870400, "synthetic": false,
  "stats": {"all": {}, "is": {}, "oos": {}, "x2": {}},
  "gates": {"min_trades": {"threshold": 100, "value": 99, "pass": false}},
  "cut": 1758556800, "oos_frac": 0.3,
  "costs": {"buy_fee_pct": 0.1, "sell_fee_pct": 0.1, "slippage_bps": 2.0, "lot_size": 0.0},
  "equity": [{"t": 1763870400, "v": 10000.0}],
  "trades": [{"entry_time": 1, "exit_time": 2, "side": "long", "entry": 1.0, "exit": 1.0, "stop": 1.0,
              "target": 1.0, "qty": 1.0, "pnl": 1.0, "r": 1.0, "bars": 3, "reason": "stop", "score": 0.0,
             "mfe_r": 1.4, "mae_r": -0.3}],
  "report": "vault/40-Backtests/2026-11-23 EMA Pullback (example) BINANCE-BTCUSDT 4h.md"
}
```

`stats` keys are the ones `lemma.backtest.metrics.stats` returns. `equity` is thinned to at most
1500 points. `verdict` is the engine's own word: `forward-test`, `iterate` or `reject`.

### Strategy targets: `GET /api/strategies/targets`, `PUT /api/strategies/targets`
Per-strategy pass marks in `config/targets.yaml` (`strategies/targets.py`). GET → `{"targets": {spec: [{metric, op,
value, note?}]}, "metrics": {key: {label, unit}}, "ops": [">=", "<="]}`. PUT `{"spec": "strategies/x.yaml",
"targets": [...]}` replaces that strategy's list (an empty list removes it; others are kept, the file's header comments
too); 400 on an unknown measure, a comparison other than >= / <=, a non-number, more than 20 rules or an unknown file.
`GET /api/backtests/{id}` and `GET /api/backtests/batch/{job_id}` add `targets`: each rule with `label`, `unit`,
`actual` (out-of-sample) and `pass` (true, false, or null when the result cannot measure it). Targets never replace the
gates.

### Stocks batch (IDX or NASDAQ): `POST /api/backtests/batch`, `GET /api/backtests/batch[/{job_id}]`
One strategy tested on many IDX or NASDAQ stocks (`backtest/batch.py`), not on the IHSG or Nasdaq index. The market
comes from the symbols or the universe, one market per job. Two modes:
`swing` = daily bars, holding capped at 60 trading days (about 3 months); `intraday` = hourly bars, holding capped at
3 trading days (21 bars: the median bars per exchange day is measured from the data, 7 for IDX 1h bars, one of them
the closing auction, and 7 for US regular hours). The cap is `min(strategy's own time_stop_bars, cap)` on a copy of the
spec; the YAML is never edited. Every stock runs with its market's costs whatever the spec says: IDX lot 100, buy 0.15%
/ sell 0.25%, one tick of slippage a fill (10 bps before 2026-12-10, D-182), on a 100,000,000 IDR account (the specs' 10,000 cannot buy one lot); US lot 1, no
commission (placeholder), 2 bps slippage, on a 10,000 USD account. Long only in both (IDX retail cannot short; US
borrow fees are not modelled). The OOS split is the
single backtest's (`oos`, last share of each stock's bars). A bar still forming when the job starts is dropped.

`POST /api/backtests/batch` body (returns `{"job_id": "a1b2c3d4e5f6"}` at once; the work runs in a background thread):
```json
{"spec": "strategies/examples/ema-pullback.yaml", "mode": "swing", "universe": "lq45",
 "symbols": null, "start": null, "oos": 0.3, "filter": "clean"}
```
`spec` is checked like `POST /api/backtests`. `mode` is `swing` or `intraday` (422 otherwise). `universe` is `lq45`
(default, IDX, `config/universe/lq45.csv`), `idx_all` (every Jakarta-listed stock on Yahoo's screener, about 840, the
IDX Brief's weekly cached list; illiquid names included), `ndx100` (NASDAQ, 101 rows, `config/universe/ndx100.csv`, refreshed by
`scripts/update_universe.py`), or crypto: `binance_top` (40 most traded Binance spot coins), `binance_all` / `bybit_all`
(every live coin USDT perpetual on the venue, about 500 each, `BINANCE:XXXUSDT.P` / `BYBIT:XXXUSDT.P`, Bybit's stock,
ETF, commodity and FX contracts left out; `data/crypto_universe.perps`, cached a week). A coin runs on its strategy's own
bars, long and short, with funding charged; the mode sets the start and the holding caps (calendar days, coins trade
every day). `symbols`, when given, wins: a list of `IDX:XXXX`, `NASDAQ:XXXX`, `BINANCE:`/`BYBIT:` coins, upper-cased and
de-duplicated, one market only, at most 60 (400 on a bad symbol, a mixed list, an empty list or more than 60). `start` (`YYYY-MM-DD`) defaults to
2018-01-01 for swing and to 720 days ago for intraday; an older intraday `start` is clamped to 720 days because Yahoo
serves about 730 days of 1h bars. The spec's own `start` is not used. `oos` is in (0, 1), default 0.3.
`filter` is `clean` (default) or `none`. `clean` adds `config/screener.yaml → backtest_filter.<market>` as extra entry
rules on each stock's copy of the spec (minimum price, average value traded over 20 sessions, no zero-volume session in
the last 5, not in a pump or its dump; see `backtest/pumps.py`), read with only the bars known on the signal bar, and
skips stocks `data/cache/pump_review.json` (the Haiku `pump-review` bot) calls manipulated; those rows carry an
`error` starting "skipped:". The job and its listing carry `filter`.

`GET /api/backtests/batch/{job_id}` (404 for an unknown id; a job still running when the server reloaded is lost):
```json
{"job_id": "a1b2c3d4e5f6", "spec": "strategies/examples/ema-pullback.yaml", "name": "EMA Pullback (example)",
 "mode": "swing", "tf": "1d", "universe": "LQ45", "start": "2018-01-01", "oos": 0.3, "cap_days": 60,
 "costs": {"buy_fee_pct": 0.15, "sell_fee_pct": 0.25, "slippage_bps": 10.0, "lot_size": 100.0},
 "status": "running", "done": 12, "total": 45, "error": null,
 "rows": [{"symbol": "IDX:BBRI", "name": "Bank Rakyat Indonesia (Persero) Tbk.", "bars": 2180,
           "period": "2018-01-01 → 2026-11-24", "trades": 5, "trades_is": 33, "win_rate_pct": 0.0,
           "profit_factor": 0.0, "expectancy_r": -0.906, "expectancy_r_is": -0.167, "return_pct": -4.41,
           "max_drawdown_pct": -4.4, "gates_passed": 1, "gates_total": 6, "verdict": "iterate",
           "time_stop_bars": 40, "result_id": "batch.a1b2c3d4e5f6.ema-pullback-example__IDX-BBRI__1d",
           "error": null}],
 "summary": null, "report": null, "started": 1763990000, "finished": null}
```
- `status`: `running`, `done` or `error` (`error` also when every stock failed, or the job crashed; `error` says why).
  `done`/`total` count stocks finished. While running, `rows` hold the finished stocks in finish order, `summary` and
  `report` are null. When finished, `rows` are in universe order. `started`/`finished` are unix seconds.
- Row numbers are out-of-sample (`trades`, `win_rate_pct`, `profit_factor`, `expectancy_r`, `return_pct`,
  `max_drawdown_pct`) except `trades_is` and `expectancy_r_is`. `profit_factor` is null with no OOS trades or no
  losing trade. A stock with no data, too few bars (under 200) or an engine error has `error` set, numbers null and no
  `result_id`. `time_stop_bars` is the cap actually used. `result_id` opens in the tester with
  `GET /api/backtests/{id}` (and `/monte-carlo`); these results are kept out of `GET /api/backtests` and the strategy
  grades, in `data/results/api/batch/`.
- `summary` when finished:
```json
{"stocks_total": 45, "stocks_tested": 44, "stocks_error": 1, "stocks_with_trades": 40, "stocks_positive": 14,
 "positive_share_pct": 35.0, "median_expectancy_r": -0.12, "pooled_trades": 412, "pooled_expectancy_r": -0.05,
 "pooled_win_rate_pct": 31.1, "pooled_profit_factor_r": 0.91,
 "pooled_gates": {"min_trades": {"threshold": 100, "value": 412, "pass": true},
                  "min_profit_factor": {"threshold": 1.3, "value": 0.91, "pass": false},
                  "min_expectancy_r": {"threshold": 0.15, "value": -0.05, "pass": false}},
 "best": [{"symbol": "IDX:ASII", "name": "…", "trades": 11, "expectancy_r": 0.109, "win_rate_pct": 36.4,
           "profit_factor": 1.18, "result_id": "batch.…"}],
 "worst": [], "verdict": "works on 14 of 40 stocks with trades (44 tested); pooled OOS expectancy -0.05R over 412 trades: no edge",
 "verdict_word": "reject"}
```
  The pooled figures use every OOS trade of every stock (R is size-free, so stocks mix). `best` and `worst` (5
  each, worst first, no overlap) rank stocks with at least 3 OOS trades. `verdict` is one honest line; it only says
  a strategy clears the pooled expectancy and profit-factor gates, never that it has an edge. `verdict_word` is
  `iterate` or `reject`, never `forward-test`.
- `report` is the vault note, `vault/40-Backtests/<date> <Strategy> IDX LQ45 swing.md` (`IDX custom` for a symbols
  list; a rerun on the same UTC day overwrites it). It has the table, the aggregates, the costs and the caveats:
  survivorship (LQ45 is today's list, so past results are biased upward), no tick-size rounding, pooled trades
  not independent.

`GET /api/backtests/batch` lists recent jobs, newest first (30):
`{"jobs": [{"job_id", "spec", "name", "market", "mode", "universe", "status", "done", "total", "verdict", "started"}]}`
where `market` is `idx` or `us` (jobs saved before NASDAQ read as `idx`) and `verdict` is the summary line or null. Finished jobs are saved in `data/results/batch/<job_id>.json` and survive a
reload; at most 4 stocks load at once across all jobs. Each job keeps one result file per stock (101 for `ndx100`) and they are
not pruned.

A finished job also has `detail` (jobs run before 2026-11-25 have none): `stats.is` / `stats.oos` (pooled over every
stock: trades, win_rate_pct, expectancy_r, median_r, profit_factor in R, avg_win_r, avg_loss_r, below_minus_1r_pct,
max_consec_losses, and for OOS avg_trade_pct, avg_win_pct, avg_loss_pct, best/worst_trade_pct, avg_bars;
return_pct and max_drawdown_pct of the trades compounded one after another at the spec's risk per trade, which
ignores overlapping positions), `stats.x2_expectancy_r` (each stock's 2x-cost run, trade-weighted), `gates` and
`verdict` (from `metrics.gates` / `metrics.verdict`, the single-backtest code, on those pooled figures), `risk_pct`,
`equity` (`[{t, v}]`, an account of 100 at each exit time), `breakdown` (`year`, `weekday`, `reason`, `hold`, `price`,
`value`: `[{label, trades, expectancy_r, win_rate_pct, avg_trade_pct}]`) and `r_hist` (`[{lo, hi, trades}]`, R
clipped to -3..10).
`GET /api/backtests/batch/{job_id}/trades` → `{"trades": [{symbol, entry_time, exit_time, entry, exit, pct, r, bars,
reason, mfe_r, mae_r, score, value_traded}], "is_r": [...]}`, the pooled OOS trades in exit order plus the in-sample R values (stored in
`data/results/batch/trades/<job_id>.json`; 404 for older jobs). `GET /api/backtests/batch/{job_id}/monte-carlo
?scope=oos|all&runs=&model=&min_score=&seed=` is the single-backtest Monte Carlo over those trades (`all` adds the
in-sample R values, which carry no `score`: with `min_score` > 0 only out-of-sample trades are used). `score` is the
number of confluences matched at entry (null on older batches).
Trades in every result now carry `mfe_r` / `mae_r`: the best and worst price while open, in R (an intrabar stop or
target caps its side at the exit price).

### `POST /api/plan/spoken`
A trade in someone's own words to the planner's fields (`src/lemma/portfolio/spoken.py`). One small Haiku call on their Claude plan sorts the
words; the symbol lookup and all arithmetic happen in code. It sizes and sends nothing.

Body: `{"text": "long sol now, stop 5% below, target 2R", "symbol": "BINANCE:BTCUSDT", "draft": {…}}`. `symbol` and `draft` are what the screen
holds, so "move the stop to 140" works. Answer: `symbol`, `said` (fields to replace), `drafted` (the model's wording for `invalidation` and
`against`, only for empty fields), `equity`, `notes` (what to check, such as a price far from the last one). 422 when no such symbol is
found, 502 when Claude fails.

### `POST /api/plan`
Sizes a trade and checks it against `config/risk.yaml`. It never sends anything anywhere. `qty` is in price units: `qty` × price is the
position's value in `currency`. For gold that is ounces, not contracts; for a pair priced in another currency (USDJPY) or in cents (corn) only the
value, the loss and the profit have a meaning (`ui/src/lib/size.ts` says it in words). IDX prices are also checked against the price steps (`price_step`).

Body: `{"symbol": "IDX:BBRI", "side": "long", "entry": 4300, "stop": 4200, "targets": [4500, 4700],
"equity": 100000000}`. `equity` is in the market's currency.

```json
{
  "market": "idx", "currency": "IDR", "lot_size": 100,
  "risk_per_trade_pct": 1.0, "risk_amount": 1000000.0, "stop_distance": 100.0,
  "qty": 4600.0, "lots": 46.0, "position_value": 19780000.0, "position_pct": 19.78,
  "fees": {"buy_pct": 0.15, "sell_pct": 0.25, "entry": 29670.0, "exit_at_stop": 48300.0},
  "loss_at_stop": 537970.0,
  "targets": [{"price": 4500.0, "rr": 2.0, "profit": 920000.0}],
  "checks": [{"id": "stop_side", "label": "Stop is on the losing side of entry", "pass": true,
              "value": null, "limit": null}],
  "ok": true
}
```

`qty` is capped by `position.max_position_pct` first, then rounded down to the lot size. In this
example the 20% cap, not the 1% risk, sets the size, so the loss at the stop is below `risk_amount`.
Because of the cap, the `max_position_pct` check cannot fail; it reports the resulting `position_pct`.
`checks` always contains `stop_side`, `short_allowed`, `min_reward_risk`, `max_position_pct` and
`size_nonzero`. `ok` is true only when every check passes. A target on the wrong side of entry is
rejected with 422.

Status codes: 422 for bad input (including unsupported symbol prefixes; `CSV:` is refused), 400 for
a bad strategy path or a broken strategy file, 404 for an unknown backtest id or bot, 502 when a data
provider fails, 504 when a bot run passes 30 minutes.

### Insider, live on-chain feeds: `GET /api/onchain?watch=true|false`
The Insider screen (D-167; `src/lemma/data/onchain/`, settings `config/onchain.yaml`, vault "On-chain Data Sources").
Free public sources, no keys, no AI. A read with `watch=true` (the default) starts the live feeds, which stop
`watch_minutes` (10) after the last such read; `watch=false` only reads (the hub's tile).
- `sources[]`: `{id, name, via, status: idle|connecting|live|down, last (unix s), note, count}` for `btc_mempool`
  (blockchain.com socket), `btc_blocks` (mempool.space socket), `eth` (public node), `hyperliquid`, `binance`, `stables`.
- `btc[]`, `eth[]` (newest first, at most 120 each; `counts` has the 24 h totals): `{chain, asset, id, log?, seen,
  status: observed|confirmed, block, amount, usd, from, to, shape, flow, ex_in, ex_out, risk}`. `amount` for Bitcoin is
  BTC moved, change back to an input address excluded; ETH, USDT and USDC rows are $5M or more. `from`/`to`:
  `{addr, owner, kind, learned, n, times}` (`times` = moves by that wallet in 24 h). `shape`: transfer, consolidation,
  batch, coinjoin, mint, burn. `flow`: to exchange, from exchange, exchange to exchange, internal, or null.
- `flows{asset}`: `{in, out, net, moved, labelled, n}` over the rows (labelled = moved amount with any label).
- `smart`: Hyperliquid top traders `{at, traders, coins[{coin, long_usd, short_usd, n_long, n_short, net_usd}],
  biggest[], net_usd}`; `smart_events[]`: positions opened, closed, flipped, added or cut by $250k or more.
- `crowd[]`: Binance `{coin, top_long, top_long_day, accounts_long, accounts_long_day, taker, at}`; `stables`:
  `{assets[{symbol, supply, d1, d7}], total}`; `blocks[]`; `price{BTC, ETH}`.
- `core`: the neural core `{desks[{id, name, events}], assets[{id, events}], links[{desk, asset, n}]}`: events seen in
  24 h by desk (whale, exchange, stables, smart, risk) and asset.
- `labels`: `{wallets, kinds, learned, commit, fetched, packs}`; `config`: `{btc_min, usd_min, watch_minutes, keep_hours}`.
CLI for the bots: `python -m lemma onchain transfers|flows|smart|stables|crowd|labels [--asset X] [--hours 24]`.

### Paper strategies that are code: `GET /api/paper-books`

`{"books": [...]}`, best letter first: the strategies on paper that are not `strategies/*.yaml` files (round 19 on). Each row has its
`market` (`idx`, `us`, `crypto`, `tw` for Taiwan, `mixed` for one account over several), name, `what`, `warning`, `grade` and `checks`, the reviewer's `tested` figures and `years`, and its live paper account. Texts come from
`config/paper_books.yaml`; the letter's rule is in `forwardtest/books.py` and never reaches the Screener or the Brief.
`waits` says which data an account is waiting for (`next_try`: when it looks again, unix seconds) and `missed` that it was too late to decide
for the last session; neither is an error. An account whose file cannot be read has `state: "unreadable"`, its `error` and no figures.
`green` (`forwardtest/green_days.py`): `days`, `weeks` and `months` as `[green, all]` over the last 90 days the account keeps, leaving out days on which nothing
moved; `early` under `need` (20) days; `plan`: the share to plan on for each, in percent, from `config/round22/green_plan.json`, or null without a planned figure.
`plan` (`forwardtest/paper_rules.py`): where the account stands against its pass and drop rules, or null without an entry in `config/paper_rules.yaml`
(remade with `scripts/research/round23/wire_pass_drop.py`). It only reports. `state`: `early` (too few days, trades or weekends; `enough` has `[so far, needed]`
of each), `waiting` (its index is not read yet, or its index or its own days stop more than 5 days short), `on_plan`, `below` (today at or under `line_pct`, its end line, drawn straight from one check to the next) or `ended`, with `why` `fall` or `check`.
`result_pct` is the account's result less `beta` x its `market`, and less Treasury bills when `less_bills`. `checks`: `day`, `ends_pct`, `keeps_pct`, and once
the day has passed `result_pct` and `verdict` (`ended`, `kept`, `open`, or `early` when it had too little to judge). The first check that ends or keeps it stands.
`split` (Coin Desk, else null): `on_exchanges`, `in_bills`, `bill_rate_pct` a year, `interest` so far, and `top_up`, the money asked for from the bills
and not there yet.

### Forward-testing bot: `GET /api/forward-bot?market=`, `PUT /api/forward-bot?market=` `{"running"?, "every_min"?, "kinds"?}`
`market`: `crypto` (the default) or `idx`; any other is a 422. Each market is its own bot with its own play, pause,
schedule and checks; the answer carries `market`, and `open` counts only that market's bot trades. The IDX bot (D-163)
trades in the paper ledger's IDX account, picks with `agents/screener/subagents/forward-picker-idx.md`, has no minimum
reward:risk (`forward_bot.idx`), no limit plans and no market read, and checks only on weekdays 09:00 to 17:00 Jakarta
(`next_at` moves to the next open hour; holidays are not known). Everything below holds for both unless it says crypto.
Crypto, paper only (`src/lemma/forwardtest/bot.py`, D-124). While it plays, every 30 or 60 minutes it runs a new
Screener scan for each kind (never an earlier one, D-126), an agent
(`agents/screener/subagents/forward-picker.md`, at most one Claude call a check) picks, and the code sizes and places
paper orders. `GET` changes nothing: `stage` (paused, waiting, scanning, picking or placing), `next_at`, the calls a day
and today, the risk % for each size and its cap, the bot's open trades, and its last 20 checks with every pick. `PUT`
changes only what it is given (`every_min` 30 or 60; `kinds` intraday, swing or both) and returns the same. Setting
`running` to true starts the AI calls. Setting it to false stops new orders, even in the middle of a check. Limits:
`config/screener.yaml → forward_bot`, and risk per trade never above `config/risk.yaml`. Its trades run their
strategy's own exits (see Paper broker). It never offers the agent a watch-only setup or one whose coin-size group
failed (`size_test.result` failed, D-128). Rassam's Paper buttons can still open both. It also offers limit plans: the
best `limit_offer` of each kind per candle, always at the low size, as limit orders at their own prices until they
expire (D-133). Since D-175 `limit_offer` is a number for each kind and intraday is 0: swing limit plans only. With no candidate of either sort, it calls no agent. Each check in `runs` has `scans`, one for each kind:
`scanned`, `universe`, `strategies`, `fired`, `offered`, `dropped` (why setups were left out, with counts), `plans` and
`plans_offered`, or just `error` if that scan failed. Each pick has `order` (market or limit) and `price` (the limit).

`books` (D-220): the paper accounts of round 19 and later in this market, WIN tier first; US, Taiwan and mixed books come with `market=crypto`. Each has `rule`, `tier`
(`WIN` or `MOONSHOT`), `venue` (`crypto`, `us`, `idx`), `state` (`waiting`, `running`, `killed`), `since`, `equity`, `return_pct`, `max_drawdown_pct`,
`positions`, `days`, `tested` (the reviewer's numbers) and `error`. Other keys differ by book. Accounts start at 100,000, or Rp 100 million for `idx`.

### Crypto brief: `GET /api/crypto-brief?key=`, `POST /api/crypto-brief`
What the next 4 hours may do, and whether Bitcoin and alts are bull, bear or mixed. Rules on free data, no AI
(`src/lemma/brief/crypto.py` and `crypto_hourly.py`, settings in `config/crypto_brief.yaml`, D-124 and D-132).
`GET` returns `{brief, keys}`: the newest brief, or the one named by `key`. `brief` is null when there is none.
- **Hourly** (`live: true`): made a minute after every 1h close while the app runs, from candles closed by then (`as_of`).
  The key is that close in Kuala Lumpur time, `YYYY-MM-DDTHH00`. Kept for 72 hours. `POST` makes the current hour's again
  (about 10 seconds, up to a minute). Older keys that don't end in `00` were made on request before briefs were hourly.
- **Daily** (`live: false`, key `YYYY-MM-DD`): closed daily candles only, at 00:05 UTC (08:05 Kuala Lumpur), no forecast.

`forecast` (null on daily briefs, or when it could not be made, with the reason in `errors`) has `as_of`, `price`
(Binance perp), `trained_to`, `candles` (the last 24 closed 1h candles: time, open, high, low, close) and
`sides.btc` / `sides.alts`. A side can be missing. Its `hours` list has, for each `h` (1 to 4):
- `p_up`: the chance the close is above the last one. `call`: `up` at 55% or more, `down` at 45% or less, otherwise null.
- `close`, and for Bitcoin `high` and `low`: the 10% and 90% points, in % from the last close.
- `test`: the hit rates on 2024-01 to 2026-10 (`hit`, against the best simple rule's `rule_hit`, and the 2026 figures).

`record` is the live 1h score (`n`, `hit_pct`, `calls`, `calls_hit_pct`, `band_pct`), null until one is scored. It comes from
`data/crypto-forecasts.csv`, where each forecast is kept as first made. The forecast never picks or sizes a trade.
Each side's verdict has its groups and checks, the case against, what would flip it, and how past verdicts did.

### Forward-test brief: `GET /api/forward/briefs`, `GET /api/forward/brief?period=day|week&key=&refresh=`
The paper account's day or week, judged by plain rules (`src/lemma/forwardtest/brief.py`, no AI). `briefs` lists the
finished ones (`data/forwardtest/`, written within five minutes of midnight in the display timezone, or when the app next
opens, up to a week back) and the `current` keys. `brief` returns the saved one, or works out the running day or week
(kept for two minutes; `refresh=1` forces it). Limit trades are judged apart from market trades (`order`), never
against a backtest, with `fills` (filled, expired, target, cancelled, fill_pct, per_order_r: each expired or
target-first order counts as 0R). A strategy entered on a buy stop stays in the market group and against its backtest, with `stop_fills` (same keys: how many of its buy stops filled, ran out or were cancelled; null when it has none). `unfilled` lists the period's limit orders that never filled. Keys look like `2026-11-29` and `2026-W48`; 404 when no paper trade was
open and no limit order ended unfilled in the period, 422 for a bad key.

### Paper broker: `GET /api/paper`, `POST /api/paper/orders`, `DELETE /api/paper/orders/{id}`, `POST /api/paper/positions/{id}/close`, `POST /api/paper/positions/{id}/reverse`, `PATCH /api/paper/positions/{id}`
Lemma's own paper broker (`src/lemma/forwardtest/broker.py`). Paper only: nothing reaches an exchange. The ledger
is `data/portfolio/paper.json` (git-ignored; delete it to start over). Starting cash per market comes from
`config/screener.yaml → hunter.paper_equity`.

- `GET /api/paper` walks every pending order and open position through the bars since its last check (1m under 4 days,
  then 5m, then 1h), then returns `{as_of, accounts: {market: {start, realized, peak, equity, open_pnl, trades, wins,
  currency}}, positions, orders, trades (newest 50), errors: {symbol: message}}`.
- `POST /api/paper/orders` body `{"symbol": "IDX:BBRI", "side": "long", "type": "limit", "price": 4300, "stop": 4200,
  "target": 4500}`. `type` is `market` (fills at the next 1m bar's open), `limit` or `stop`; `price` only for the last
  two. Size comes from `portfolio.risk.plan`; the order must then pass the per-trade checks in
  `config/risk.yaml` except the minimum reward:risk (D-108), and fit the account, counting open positions and pending
  orders. No portfolio limits apply. Returns `{ok, order, checks}`; `ok: false` means a
  limit refused it and nothing was queued. 422 on bad input: off the IDX tick, or a limit/stop that would fill at once.
- `POST /api/paper/setups` body `{"items": [{"symbol", "spec", "side", "order"}], "job_id": "<scan id or null>"}` (1 to 60
  items): the Screener popup's Paper buttons. `order` is `market` (default: a market order at the setup's stop and
  target, with the strategy's own exits below) or `limit` (the setup's limit plan; or a coin's own plan, with `spec` `limit:intraday` or `limit:swing` and the
  scan's `job_id`). Every price is read from the saved scan, never from the request, and the setup stays on the trade. A
  limit plan that has run out is refused. A `market` item whose strategy enters on a buy stop (`entry.stop`, D-165:
  the saved scan's `plan.entry_stop`) is placed as a stop order at `plan.entry` instead, live for its sessions; one
  already traded through goes in at market, and one whose sessions have passed is refused. Returns `{results: [{symbol, side, spec, ok,
  error, refused: [check], type, price}]}` in the same order; one refusal never stops the rest. `type` is the order it
  became (`market`, `limit` or `stop`) and `price` where it waits (null at market); both are missing on an item that failed before it was placed.
- A market order from a setup runs its strategy's own exits (D-128), as in the backtest: the exit rule (`exit_when` /
  `exit_short_when`), early profit, time limits (the strategy's own and the batch tests' holding limits), partial
  take-profits, break-even, SL+ and the trailing stop. Rules checked at a candle's close (exit rule, early profit, time
  limits, and the moves of the stop) act on the strategy's own candles, from the next paper bar; stops, targets and
  partials use the paper bars (1m at first). A strategy without a target gives the trade none (`target` null): only
  the stop, its exits or the Close button end it. It used to be sold at 2R.
- The stop and target keep their planned distances from the actual fill, and the size uses the same distance. The order
  is refused (`error`: "Too late") when the price is 0.25R or more from the planned entry, past it or back towards the
  stop (`config/screener.yaml → forward_bot.late_r`).
- Each such trade keeps a copy of its strategy's file next to the ledger (`data/portfolio/paper-specs/`, `exits`), so
  editing or deleting the strategy never changes it. A setup of a deleted strategy is refused. Limit orders, hand-made
  orders, reversals and trades opened before D-128 have no strategy exits: one stop and one target. The all-coins
  limit plans (`limit:intraday`, `limit:swing`) have no strategy. A closed trade's `reason` is `stop`, `target`,
  `manual`, `exit_rule`, `early_profit`, `time_stop` or `soft_time_stop`.
- A Screener limit order has `expires` (unix seconds). It ends unfilled then, or once a closed bar reaches its target
  first; the ledger's `unfilled` list keeps these and the cancelled ones for the brief. Hand-placed orders never expire.
- Each order, position and trade carries `setup` (`how`: recorded, matched or possible; `strategy`, `spec`, `tf`,
  `grade`, `watch_only`, `size_test`; null when unknown). See `src/lemma/forwardtest/setups.py`.
- `DELETE /api/paper/orders/{id}` cancels a pending order. `POST /api/paper/positions/{id}/close` exits at the next bar's
  open. `POST /api/paper/positions/{id}/reverse` does that and opens the opposite side at the same open, sized and
  checked like any order (same answer as `POST /api/paper/orders`), with the first stop and target distances mirrored.
- `PATCH /api/paper/positions/{id}` body `{"stop": 4250}` and/or `{"target": 4600}` moves the stop or target; each must
  stay on its side of the last price. 404 when the order or position is gone.

Fills: bars that start after the order only; stop checked before target (and partials) on every bar, and only the stop
on the fill bar; fees per side, slippage on market and stop fills, IDX ticks against the trader, perp funding per 8 hours.

### `GET /api/bots`
```json
{"bots": [{"id": "research", "name": "Research Analyst", "role": "…", "model": "opus",
           "steps": [{"id": "map", "run": ["technicals"], "parallel": false, "gate": null, "when": null, "on_fail": null, "note": null}],
           "subagents": [{"name": "technicals", "description": "…"}]}]}
```
`steps` is the bot's internal workflow (empty when it has none). `run` holds one name, or several when `parallel` is true.

### `GET /api/workflows`
```json
{"workflows": [{"id": "new-position", "name": "New Position Check", "description": "…", "trigger": "manual",
                "steps": [{"id": "context", "run": ["research.technicals", "news", "insider"], "parallel": true,
                           "gate": null, "when": null, "on_fail": null, "note": null}]}]}
```
Same step shape as the bots. A gate step has `run: []` and the condition in `gate`. Names are bot ids, `bot.subagent`, or a bot's own subagent.

### `GET /api/events`
The top bar's "Coming up", soonest first (live ones first); rules in `config/events.yaml`, code in `src/lemma/events.py`.
```json
{"now": 1795600000, "error": null,
 "events": [{"title": "FOMC press conference", "start": 1796844600, "end": 1796848200, "impact": "High", "kind": "fed",
             "url": "https://www.federalreserve.gov/live-broadcast.htm", "source": "FOMC calendar", "live": false}]}
```
Sources: the FOMC decision days in the config, the Quant calendar feed (same cache) and `manual:` entries. `live` means the clock is inside the window of an event that has a stream `url`; it is not a check of the stream. If the calendar feed fails, the config events still come back and `error` says so.

### `GET /api/top-alerts?watch=false`
The pop-up with a ding (`ui/src/components/BigMoment.tsx`): only the few moments worth looking up for. Code in `src/lemma/top_alerts.py`.
```json
{"now": 1798031281, "items": [
  {"id": "event:1798032600", "kind": "event", "title": "PCE inflation", "note": "The inflation figure the US central bank watches most.", "start": 1798032600},
  {"id": "move:0xabc:12", "kind": "insider", "title": "$85M of ETH sent to Binance", "note": "Coins on an exchange can be sold. A hint, not a signal.", "start": null}]}
```
Releases: the `top:` list in `config/events.yaml`, within `lead_minutes`; the same minute is one item, and `manual:` entries always count. Insider moves:
`pop_up:` in `config/onchain.yaml`, only what the on-chain feeds saw in the last `fresh_minutes`. `watch=true` keeps those feeds running (the UI sends it while the app is in view). The UI shows each `id` once.

### `POST /api/bots/{id}/run`
Body: `{"task": "…"}`. Runs the bot through the local Claude Code CLI on the Claude subscription
(`lemma.core.claude_cli.run_bot`). It can take minutes. Returns `{"ok": true, "result": "…markdown…",
"duration_s": 42.0}`.

### `POST /api/bots/{id}/start`
Same body as `/run` (`{"task": "…"}`), but it answers at once with `{"key": "…"}`. The run belongs to the backend: a page that is
reloaded or closed does not end it, only `/stop` or the end of the app does. Unknown or disabled bot: 404.

### `GET /api/bots/live`
The runs going on now: `{"runs": [{"key", "bot", "bot_name", "task", "started"}], "improving": [{"key", "spec"}]}`. A page picks
the runs up again after a reload; `improving` lists the Improve jobs. `make api-reload` waits for both.

### `GET /api/bots/live/{key}?after=0`
What a run did after its first `after` events: `{"events": […], "ended": false}`. The Desk asks this every second and draws its live
view from it. A finished run stays for 15 minutes; after that, or after a restart, 404. Each event has `t`, the time in ms. In the
order they can arrive:
- `{"type": "start", "bot", "model", "team": [subagent names], "run_id"}`: `run_id` is what `/stop` takes.
- When the task names a symbol (`IDX:RAJA`, `$RAJA` with "idx", `$SOL`…), first a step with `"id": "pack"`: the data pack is fetched
  (at most 25 s) and its path handed to the bot and every subagent. Its `step_done` has `"ok": false` and a `detail` if it failed.
- `{"type": "step", "id", "tool", "kind", "label", "detail", "sub"}`: a tool call started. `kind` is `search`, `crawl` (a web page or
  fetched data), `read`, `scan`, `write`, `delegate` (asking a teammate), `plan`, `compute` or `tool`; `sub` is the teammate doing it, or null.
- `{"type": "step_done", "id", "ok"}`
- `{"type": "think", "sub"}` and `{"type": "say", "chars", "sub"}`: the bot is thinking, or writing (only the length, never the text).
- last: `{"type": "result", "ok", "result", "duration_s", "cost_usd"}` or `{"type": "error", "status", "message"}` (502 failed,
  504 timed out or stuck: no event for `agents.stall_seconds`, default 600; 499 stopped).
Each run is isolated from the Claude Code sessions on the machine: no inherited session variables, only this project's settings
(no personal plugins or hooks), no MCP servers, and a tool call that would need approval is refused at once (`--permission-prompts none`).

### `POST /api/bots/runs/{run_id}/stop`
Ends a live run; its last event is then `{"type": "error", "status": 499, "message": "You stopped the run."}`. `{"ok": true}`,
or 404 when no live run has that id (it already finished).

### `GET /api/bots/runs?limit=300`
Every question sent to a bot from the app or the command line, newest first, without the answers. One file per run in `logs/runs/`
(git-ignored), written when the run starts and again when it ends (`src/lemma/core/run_log.py`).
```json
{"runs": [{"id": "20261224-060215-news-1f0c…", "run_id": "1f0c…", "bot": "news", "bot_name": "News Desk", "question": "What in today's IDX news moves prices?",
           "started": 1798063455.2, "status": "done", "duration_s": 661.5}]}
```
`question` is the user's own words (300 characters at most), without the scope or the earlier chat the app puts before them. `status`: `running`, `done`,
`error`, `stopped` (the Stop button) or `cut` (the app closed or reloaded first). `run_id` is null on runs from before 2026-12-24.

### `GET /api/bots/runs/{id}`
One of them, with `result` (the answer, null unless `done`) and `error`, and the whole question with its News Desk scope, so it can be asked again. 404 when there is no such run.

### `GET /api/heatmap?market=us|idx|crypto|forex|commodity`
One tile per symbol for a treemap: sized by `size`, coloured by `change_pct`, grouped by sector. `forex` and `commodity`
tiles are equal size (`"size_by": "equal"`, `size` 1), grouped Majors / Crosses / Asia & EM / Dollar index and Metals /
Energy / Agriculture, coloured by the daily change of Yahoo daily closes (commodities: front-month futures).

```json
{
  "market": "us", "as_of": "2026-11-23T11:42:10Z",
  "source": "Constituents: S&P 500 constituents with GICS sector from https://… (fetched 2026-11-23). Market cap and daily closes: Yahoo Finance.",
  "size_by": "market_cap", "currency": "USD",
  "groups": [{"name": "Information Technology", "items": [
    {"symbol": "NASDAQ:AAPL", "ticker": "AAPL", "name": "Apple Inc.", "size": 4978144230441.0,
     "change_pct": -1.9, "last": 342.56}]}],
  "missing": [], "note": null, "refreshing": false
}
```

| market | universe | `size_by` | groups | change |
|---|---|---|---|---|
| `us` | S&P 500, `config/universe/sp500.csv` (503 names, GICS sector) | `market_cap`, USD | 11 GICS sectors | last daily close vs the one before |
| `idx` | LQ45, `config/universe/lq45.csv` (45 names) | `market_cap`, IDR | Yahoo Finance sectors | last daily close vs the one before |
| `crypto` | the 100 most traded Binance USDT spot pairs, live | `volume` (24h, USDT) | one group, `Crypto` | rolling 24 hours |

- Groups are ordered biggest first, and so are the items inside a group.
- `symbol` opens in the chart as is (`NASDAQ:`, `NYSE:`, `IDX:`, `BINANCE:`; `US:` when Yahoo gave no exchange).
- A symbol with no market cap gets no tile and is listed in `missing`. A tile can have `change_pct` and
  `last` set to `null` when its price did not load. `note` is a sentence to show under the map, or `null`.
- `as_of` is when this map was built (UTC). A map is fresh for 15 minutes. After that the old map is
  returned at once with `"refreshing": true` while a new one is built in the background; ask again in
  about 30 seconds to get it. Only the very first call for a market waits for the providers.
- Measured on 2026-11-23: first build `us` 84 s, `idx` 12.5 s, `crypto` 2.6 s; rebuild with the day
  cache `us` 34 s, `idx` 5 s, `crypto` 2.3 s; a fresh or stale map 2 to 7 ms.
- Market cap, exchange and sector are kept for a day in `data/cache/heatmap/`; the built map is saved
  there too, so a restart serves the last map at once.
- The stock lists are files that name their source and fetch date; refresh them with
  `python scripts/update_universe.py` after an index rebalance. The LQ45 list comes from Wikipedia and
  can lag IDX's current review; IDX sectors are Yahoo's, not IDX-IC. Stablecoins and leveraged tokens
  are left out by `config/universe/crypto.yaml` (a hand-kept list plus a peg rule).
- Errors: 422 for an unknown market; 502 with a sentence when no map exists yet and a provider fails.

### `GET /api/movers?limit=20`
The biggest Binance USDT spot movers over the last hour, for the ticker tape (`ui/src/components/TickerTape.tsx`).
`limit` is 1 to 50, default 20. Sorted by absolute `change_pct`, largest first. Stablecoin bases, leveraged
tokens (UP/DOWN/BULL/BEAR) and non-ASCII names are dropped. The universe is the 150 USDT pairs with the
most 24h quote volume. Source: `GET /api/v3/exchangeInfo` (cached a day), `GET /api/v3/ticker/24hr`, then
`GET /api/v3/ticker?windowSize=1h&type=FULL&symbols=[…]` in chunks of 100. About 480 weight a minute against Binance's 6000.
The response is cached 60 s and concurrent requests share one fetch. On a provider error the last good list
comes back with `"stale": true`; with no last good list the route answers 502.
```json
{
  "as_of": "2026-11-23T12:00:00Z",
  "window": "1h",
  "source": "Binance spot, rolling 1h",
  "stale": false,
  "movers": [{"symbol": "BINANCE:BLESSUSDT", "ticker": "BLESSUSDT", "change_pct": 36.75, "last": 0.020038}]
}
```
### `GET /api/voice`, `POST /api/voice/setup`, `POST /api/voice`
Speech to text on this computer (`src/lemma/core/voice.py`, whisper.cpp; free, nothing is stored or sent out). `GET` answers
`{supported, ready, running, bytes, size, error}`; `supported` is false on Intel Macs. `setup` starts the one model download (190 MB);
poll `GET` for `bytes` of `size`. `POST /api/voice` takes raw 16-bit mono samples at 16 kHz (two minutes at most, else 413) and answers
`{"text": "..."}`, empty when nothing was said; 502 with the reason when the engine fails. `?near=ALII,SOL` (tickers on screen) helps the
spelling. `?live=1` reads a piece while the person still talks: quicker, and with `parts`, `[sentence, second it ends]`. An empty body
only wakes the engine up; it goes 30 seconds after the last piece.
### `GET /api/news/{group}?limit=60`
Free headlines for `us`, `idx`, `crypto` or `macro` (forex and commodities) (`src/lemma/data/news.py`, feeds in `config/news.yaml`), newest first,
deduplicated by link and title. No model reads them, so they cost no Claude tokens. Cached 60 s per group with
stale-while-revalidate: past a minute the last result returns at once and one background fetch refreshes it.
`tags` lists the watchlist symbols (`config/markets.yaml`) a title names: the ticker in capitals, or the company or
coin name. `sources` reports each feed's item count and its error, if any. Unknown group: 404.
`labels` and `important` come from the keyword rules under `importance:` in `config/news.yaml` (Earnings, Deal, Legal,
Hack, Listing, ETF, Bankruptcy, Halt, Macro, Leadership are important; Dividend, Rating, Token are labels only); they
read the title only, so they are a first pass, not a judgement.
```json
{"group": "idx", "name": "IDX stocks", "fetched_at": 1795454146, "refresh_seconds": 60,
 "sources": [{"name": "IDX Channel", "count": 10, "error": null}],
 "items": [{"id": "c8b7b1d418ab", "title": "…", "url": "https://…", "source": "IDX Channel",
            "published": 1795453700, "summary": "…", "tags": ["IDX:BUMI"],
            "labels": ["Deal"], "important": true}]}
```
### `GET /api/news/search?symbol=IDX:BBRI&hours=72&limit=30`
Headlines about one stock or coin: Google News for its ticker or coin plus the matching items of its group's feeds,
newest first, deduplicated by title, with the same `labels` and `important`. `symbol` is a full symbol (the News
screen fills it from `GET /api/symbols`); the group follows its prefix (`IDX:` idx, a Binance or Bybit prefix crypto,
anything else us). `hours` 1 to 336, `limit` 1 to 100. Cached 5 minutes per symbol; no AI, so no tokens. Google's own
matching decides relevance, so some results only mention the symbol in passing.
```json
{"symbol": "IDX:BBRI", "group": "idx", "hours": 72, "items": [{"id": "…", "title": "…", "source": "Ajaib (Google News)", "labels": [], "important": false}]}
```
The bots use the same data from the command line: `python -m lemma news us|idx|crypto|macro`, `news SYMBOL --hours 72`
(Google News plus the feeds) and `python -m lemma fundamentals SYMBOL` (Yahoo via yfinance: statements, ratios,
valuation, next earnings), all JSON.

### `GET /api/agent-files?path=` · `PUT /api/agent-files`
The workflow map's editor (`src/lemma/core/agent_files.py`). Only `agents/**/*.yaml`, `agents/**/*.md` (not
`_schema`) and `workflows/*.yaml`; anything else is 403. GET returns `{path, text, hash}`. PUT takes
`{path, text, base_hash}` and saves only if the file still has that hash (else 409), it parses (else 422), and the
registry gains no new error (else 422 with `detail.errors`, and the file is restored). After a save it rebuilds the
Agent Map note and the Agent Canvas, returning `{path, hash, warnings}`.

### `POST /api/screener/scan` · `GET /api/screener/scan/{job_id}` · `GET /api/screener/scan?market=&kind=&venue=`
The Screener popup's Run (`src/lemma/screener/scan.py`, no AI, free data). POST `{"market": "idx|us|crypto",
"kind": "intraday|swing", "venue": "all|binance|bybit"}` (default `all`: Binance and Bybit, each coin once) starts a scan in its own process and returns `{"job_id"}`; a scan of
the same market, kind and venue still running is reused. GET by id returns the job: `status` (queued, running, done,
error), `progress` `{done, total, stage}`, and when done `result`: `{market, kind, venue, as_of, what, scanned,
universe, matches, min_share, strategies: [{spec, name, tf, grade}], note, errors, rows}`. Each row: `symbol, name, side,
strategy, spec, strategy_grade, tf, fired, share, met, total, missing, plan {entry, stop, targets, target_note, atr_pct,
value_traded}, hold, flags, pump, bar_time, grade, score, risk, rr, why`, and for crypto `venues` (the exchanges that list the
coin), `watch_only` and `size_test`: how the strategy did on coins of this size, from the `coin_ranks` of its file
(`docs/strategy-dsl.md`), or null when it has none. It is `{rank, first, to, result, trades, win_pct, breakeven_pct,
avg_r, avg_r_without_best_3, period}`; `rank` is the coin's 30-day volume rank among Binance perpetuals (null for a coin only on Bybit), and
`result` is `supported`, `failed`, `unknown` (a rank no group covers is just `{rank, result: "unknown"}`) or `unavailable` (Binance
candles are missing from this scan, so the coin could be in another group; the bot skips it). A
`failed` group caps the trade grade at D. When no crypto strategy of that kind is live, `result.watch_only` is true, the best retired ones are
used, rows are capped at D and never alert, and `watch_why` says why. With none at all (crypto intraday may have
none for now), `rows` is empty and `note` says so; the scan still checks every coin. Crypto scans also carry limit-entry plans
(`src/lemma/screener/limits.py`, untested): `plan.limit` on each row (null when no level fits) and `coins`, one entry
per coin: `{symbol, name, venues, tf, price, bar_time, long, short}`, each side a plan or null, with the counts in
`coins_note`. A plan has `entry, stop, targets, level, zone, rr, expires, size_pct, cost_r, thesis, invalidation,
against`, plus `grade, score, risk, why, met, total, flags` on coins and `tps` on rows. A row needs at least 70% of one live
strategy's entry rules and confluences on the last closed bar; `grade` and `risk` come from
`src/lemma/screener/tradegrade.py`. The GET with query parameters returns the newest job of that market and kind, or
`null`. 400/422 on a bad market, kind or venue; 404 for an unknown job.

### `GET /api/screener?group=crypto|idx|us&venue=all|binance|bybit`
Crypto defaults to `all`: one row per coin with `venues`, `listed` (coins per venue) and `missing_venues`. A coin on both
keeps Binance's symbol and numbers (Bybit's when Binance had no trades); they are never added up.

The Screener screen's table (`src/lemma/screener/`, UI `ui/src/views/ScreenerView.tsx`), in the shape of Orion
Terminal's. Free public data only. Built on demand and then served stale-while-revalidate: the first request waits
(crypto about 30 s, S&P 500 up to a minute), later ones answer at once and start one background rebuild when the
table is older than `config/screener.yaml → refresh_s` (crypto 60 s, stocks 300 s). The last table is mirrored to
`data/cache/screener/` so a restart opens on it (`"stale": true` until the first rebuild). Nothing is fetched while
nobody asks. `quick_filters` (the chips) come from `config/screener.yaml`.
- **crypto**: every TRADING USDT perpetual on Binance USDT-M futures (~520) or Bybit linear (~830). `symbol` is the
  chart's `BINANCE:BTCUSDT.P`. Columns: `last`, `trd_15m` (trades in the last three 5-minute candles; Binance only,
  `null` on Bybit), `chg_5m` / `chg_1h` (last price against the close 1 / 12 five-minute candles back), `chg_1d`
  (venue's 24 h), `vol_1h` (quote volume, last 12 candles), `vol_1d`, `rvol_1h` (vol_1h ÷ 24 h hourly average),
  `oi` (USD), `oi_chg_1h` (contracts, 12 five-minute points), `funding_h` (current rate ÷ interval hours, in %),
  `vlt_1h` (last hour's high-low range as % of its low), `yz_vol` (Yang-Zhang volatility of the last 288 five-minute
  candles, 24 h, annualised % with 365 days a year; `null` until 289 candles are held), `spark` (49 closes, every
  30 min over 24 h).
  Calls per rebuild: all-symbol tickers and funding, plus 1–3 new candles per symbol (289 on the first load);
  open-interest history at most every 5 min. Binance stays near 600 weight/min (limit 2,400).
- **idx / us**: LQ45 or S&P 500 plus the watchlist: a year of Yahoo daily bars (re-downloaded every `refresh_s.stocks_daily`, 300 s) with today's session from Yahoo 1-minute bars on every rebuild (`refresh_s.stocks`, 60 s; Yahoo delays IDX about 10 min, `live_at` = the newest minute). IDX only: a close Yahoo has not posted comes from the exchange's daily summary, and if Yahoo sends no daily bars the table is built from the IDX Brief's cached official bars; `source` names what was used. Columns:
  `last`, `chg_1d` / `chg_5d` / `chg_1m` (1 / 5 / 21 sessions), `gap`, `volume`, `lots` (IDX), `value`, `rvol`
  (vs 20 sessions), `vlt` (ATR 14 as %), `yz_vol` (Yang-Zhang volatility of the last 20 daily bars, annualised %: 242
  sessions a year for IDX, 252 for US; `null` under 21 bars), `from_high` (vs 52-week high, dividend-adjusted),
  `spark` (30 closes).
  No intraday columns. `behind` lists tickers whose newest session Yahoo sent without prices (they keep their
  last close; `session` is that date). `missing` lists tickers Yahoo returned nothing for after one retry.
- Errors: 422 for an unknown group or venue; 502 when no table could be built.

### `GET /api/symbols?q=btc&limit=12`
Type-ahead symbol search (`src/lemma/data/symbols.py`, used by `ui/src/components/SymbolInput.tsx` and the ⌘K
search) over free lists: USDT spot pairs and USDT perpetuals (`BTCUSDT.P`, TradingView's notation) on Binance and
Bybit, from each venue's market list via ccxt (cached a day) with Binance's coin names, plus LQ45 and the S&P 500
from `config/universe/`, plus the forex and commodity lists there (`forex.yaml`, `commodities.yaml`: `FX:EURUSD`,
`TVC:DXY`, `COMEX:GC1!` gold…, with aliases: "xau" or "gold" → `COMEX:GC1!`, "oil" → `NYMEX:CL1!`, ranked first). Order: exact ticker or coin ("btc" → BTCUSDT, "pepe" → 1000PEPEUSDT.P too), ticker prefix,
a word of the name ("bank" → BBCA), then contains; ties put watchlist symbols first, then shorter tickers. A prefix
limits the market (`IDX:BB`) or the venue (`BYBIT:ETH`); a trailing `.P` keeps perpetuals only (`sol.p`). `q` 1–24
characters (422 otherwise), `limit` 1–50. A venue that fails to list is left out and retried after 5 minutes.

Perpetuals chart and quote like any pair, but `POST /api/backtests` refuses them (422) until funding payments are
modelled: a perp backtest without funding would leave out a real cost.
```json
{"results": [{"symbol": "BINANCE:BTCUSDT", "ticker": "BTCUSDT", "name": "Bitcoin", "market": "crypto"}]}
```
The order of the rows (round 22). Crypto rows, also in the Today view, carry `coin_rank`: null, or `{place, of, grade, beats, wins, why, against}`
(`src/lemma/screener/coin_rank.py`); each entry of `coins` carries `coin_rank`: null, or that object for `long` and for `short`. IDX swing rows,
also in the Today view and on the Brief's swing picks, carry `stock_rank` (`src/lemma/screener/idx_order.py`): `{grade, place, of, votes, up20_pct,
mean20_pct, win20_pct, loss20_pct, worst_year_pct, best_year_pct, day, why}`, with `grade` null and only `day` and `why` when the stock was not ranked. `wins` (made money), `beats` (beat the usual coin)
and `up20_pct` (up after 20 sessions) are out of 100: the past record of names ranked like this one, for coins over 7 days with the ranking's own stop
and target. They are never the record of the setup beside them. `coin_order` / `stock_order`: `{day, of, error, note}`, `day` null when the scan kept its old order.

### `GET /api/snapshot?symbol=IDX:BBCA`
The Home quote panel (`ui/src/home/QuotePanel.tsx`), computed from about 420 days of **daily bars only**, the same
free data the chart loads (`src/lemma/data/snapshot.py`). There is no order book, running trade, broker or
foreign-flow data: those need a paid exchange feed. Cached 60 s.
- `avoid` (US and IDX, else null). US: the do-not-hold list for small companies (`src/lemma/data/do_not_hold.py`): `{as_of, known, reasons, fell, middle_pct,
  worse}`. `as_of` is the list's date, `known` the newest reason's, `fell` how many of 100 such stocks fell over the next half year in the test,
  `middle_pct` the middle result. The list is `config/round22/us_do_not_hold.csv`, remade by hand with `scripts/research/round22/wire_do_not_hold.py`;
  an entry lapses by itself. The same `avoid` is on `/api/research/pack` and `/api/symbol-details`.
  IDX: a weak latest quarter (`src/lemma/data/weak_quarter.py`): `{as_of, known, report, yield_pct}`. `known` is the day the report went up on
  idx.id, `yield_pct` its quarter's profit times four in percent of the market value that day, `as_of` the session it was last worked out on (once
  a day). It is also on `/api/stock/analysis`, on the rows of `/api/screener/scan`, `/api/screener/scan/{job_id}` and `/api/screener/today`, and on
  the picks of the newest `/api/brief`. It is read when the route is asked, and it removes or reorders nothing.
- `stats`: the last daily bar against the one before. `lots` is IDX only (volume ÷ lot size). `value_est` is
  volume × typical price, an estimate. `avg_volume_20` covers the 20 sessions before the last bar; `rel_volume`
  is the last bar's volume against it (a session still trading reads low). `atr_14` uses Wilder smoothing.
- `limits` (IDX only): ARA / ARB from `config/markets.yaml → idx.auto_rejection` and `tick_size_bands`, snapped to
  the price grid (ARA down, ARB up). `session` uses the previous close as reference (for while the last bar's
  session trades), `next` the last close (for once it has closed). `stale` is true after `valid_until`. From the
  date in `auto_rejection.next.valid_from` (2027-01-01) the `next` rule set applies; `provisional` is true while that
  set rests on BEI's announced plan, not on a confirmed decision, and `valid_until` is `""` when no end date is known.
- `levels`: day, previous day, 5-day, 20-day and 52-week highs and lows, plus confirmed daily swing points
  (3 bars each side) from the last 120 bars. Levels within 0.15% merge into one row. At most 6 per side, each side
  highest price first. `dist_pct` is against the last close.
- `history`: the last 10 sessions, newest first.
- Errors: 422 for an unsupported symbol; 502 when the provider fails or has fewer than two daily bars.
```json
{
  "symbol": "IDX:BBCA", "market": "idx", "t": 1795392000,
  "last": 5675, "prev_close": 5550, "change": 125, "change_pct": 2.25,
  "stats": {"open": 5475, "high": 5750, "low": 5425, "prev_close": 5550, "volume": 200829700, "lots": 2008297,
            "value_est": 1.128e12, "avg_volume_20": 240459625, "rel_volume": 0.84, "atr_14": 212.5, "atr_pct": 3.74,
            "high_52w": 8033.1, "low_52w": 4740},
  "limits": {"session": {"ref": 5550, "ara": 6650, "arb": 5175, "tick": 25, "valid_until": "2026-12-31", "stale": false},
             "next": {"ref": 5675, "ara": 6800, "arb": 5300, "tick": 25, "valid_until": "2026-12-31", "stale": false}},
  "levels": {"above": [{"price": 5750, "label": "Day high", "dist_pct": 1.32}],
             "below": [{"price": 5675, "label": "Prev day high", "dist_pct": 0.0}]},
  "history": [{"t": 1795392000, "c": 5675, "chg_pct": 2.25, "v": 200829700, "rel_volume": 0.84}]
}
```
### `GET /api/research/pack?symbol=IDX:AYAM[&refresh=1]`
The research pack: the numbers behind a Research Analyst report, built by code from free data with no AI
(`src/lemma/research/pack.py`, D-032). The report window draws it (`ui/src/research/ResearchPack.tsx`) when a
bot answer's `lemma` block holds `"research": {"symbol": …}`. The route serves the saved file
`data/cache/packs/<IDX-AYAM>.json` (the one the bot read) and builds it only when there is none or `refresh=1`.
The same data is available from the CLI as `python -m lemma pack SYMBOL [--full]`.
- `price`: last, change, `rvol` = volume ÷ 20-session average **including today** (TradingView's Volume MA), MA20
  and MA50 of the close. `lot_size` > 1 means IDX (show lots).
- `range`: high and low of the 125 sessions before today. `levels` are listed highest first: targets (1.272 / 1.618
  extensions of that range, on IDX's tick grid), the breakout level (the range high), `last`, any overhead MA zone
  or average cost, then the supports (MA20–MA50 zone, 3-month low, average cost, bottom of the cost range). Levels
  within 1% merge. `pct` is measured from the last price, to a zone's middle.
- `cost`: Position Cost Distribution (`ta/cost_distribution.py`): 125 daily bars, 100 rows, turnover base = shares
  outstanding (crypto: Yahoo `<COIN>-USD` circulating supply and all-venue volume). `average` is the
  share-weighted mean; `profit_ratio` is the % of holdings at or below the last price. `null` when no share count
  is available.
- `flow`: 5 sessions of 1-minute bars, each bar classed as one trade. Stocks are signed by the tick rule, Binance by
  taker-buy volume. Tiers: top 10% of minutes by value = large, next 40% = medium, rest = small. `null` for venues
  without a taker split (Bybit) or when there are no minute bars. This is a stand-in for trade-size flow, which
  needs the paid running-trade feed.
- `verdict`: evidence matrix (up to 5 factors × 0–2 points, scaled to /10 over the factors present), bias, decision
  level, risk line, confirmations, conclusion, execution rule. `scenarios`: confirmed breakout, constructive
  retest, risk-off.
- Forex and commodities (`FX:EURUSD`, `TVC:DXY`, `COMEX:GC1!`): currency and index bars have no volume on Yahoo, so
  `price.rvol`, `flow` and `cost` are `null` and the matrix has 2 factors. A future has `flow.unit: "contracts"`
  (amounts are contracts, not money; days follow the exchange trade date), `cost: null` and `price.value: null`.
- `notes`: what is missing and why; `sources`: where each part came from. `chart`: levels for the report's candles.
- Errors: 422 for an unsupported or `SYNTH:` symbol; 502 when Yahoo or the exchange fails.
```json
{"symbol": "IDX:AYAM", "name": "PT Janu Putra Sejahtera Tbk.", "as_of": "2026-11-23",
 "price": {"close": 520, "change_pct": 4.0, "rvol": 1.06, "ma20": 493.9, "ma50": 497.24, "lot_size": 100},
 "range": {"high": 555, "low": 288, "sessions": 125, "broken": false},
 "levels": [{"key": "target1", "label": "Target 1", "price": 630, "pct": 21.15, "kind": "target"}],
 "cost": {"average": 395.29, "pct_above": 31.55, "profit_ratio": 98.77, "low": 289.34, "high": 553.67},
 "flow": {"method": "tick", "large_net_5d": 2.37e10, "positive_sessions": 4},
 "verdict": {"bias": "Constructive, conditional", "score": 8, "max": 10, "decision_level": 555, "risk_line": 434}}
```


### `GET /api/coin/analysis?symbol=BINANCE:SOLUSDT[&refresh=1]`
One Binance or Bybit coin for the Brief's Coin analysis tab (`src/lemma/research/coin.py`, D-166): `summary`
(bias, score, insights, what is wrong, what to do, what to watch, scenarios), `performance`, `derivatives` (funding,
perp premium, taker-buy share; null with no Binance perpetual), `market` (Bitcoin against its 200-day and 50-day
averages), `statistics`, `setups` (every crypto strategy that is not retired, `fired_long` / `fired_short`, plans from
graded strategies only), `concepts` and `pack`. Closed daily bars only, free public data, no AI. Kept 5 minutes;
`refresh=1` rebuilds. Stock and coin analysis builds run one at a time (a second request waits, then reads the first
one's result if it is the same symbol). 422 for a symbol that is not a Binance or Bybit pair, 404 for a coin with under 30 daily bars.

`concepts` (also on `GET /api/stock/analysis`) is the concept spine (`src/lemma/research/concepts.py`): one row
per idea in `config/concepts.yaml` with `states` (each `read:` expression on the last closed bar), `active`, `sides`,
`evidence` (`verdict`, `note`, `quote`, `source`, `basis`, `rows`: what the vault notes state for this market, quoted word
for word from `config/evidence.yaml`; several results that disagree give `mixed`, and `rows` keeps each one),
`strategies` that use it with status and grade, `live`, `dropped` and `best_grade` (running strategies only).
`also` lists the same kind of quoted result for this market where it is about no library idea (anomalies, macro,
options, exits, sizing).

### `GET /api/avgdown?symbol=IDX:BBRI&avg=4000&lots=10[&cancel=][&stages=50@3600][&targets=4200][&equity=][&gate=]`
Average-down maths for one losing long on the last closed daily bar (`src/lemma/portfolio/average_down.py`, the
figures of `python -m lemma avgdown`): `position`, `budget`, `stages`, `checks`, `move` (cut, add, trim, wait or
hold), `why`, `bar`. `lots` are the market's lots (IDX: 100 shares); `shares` overrides. `stages` and `targets`
repeat. The position is the caller's: nothing is guessed, saved or ordered. 422 with a plain sentence on bad input.

### `GET /api/horizons?group=idx|crypto|world`
Where each market of a Brief page may be in 1 day, 1 week, 1 month, 3 months, 1 year and 3 years (`brief/horizons.py`, no AI, kept 15
minutes): `{group, made_at, items}`. An item has `symbol`, `name`, `as_of`, `price`, `unit` (`pct`, or `bp` when the numbers are a yield in percent),
`past` (recent closes, `[unix seconds, close]`), `verdict`, `method`, `source` and `rows`. A row has `span`, `label`, `until`, the bounds `lo80 lo50 mid hi50 hi80` for the close on that
date, `p_up` and `base_up` (null where history holds about one separate period), `call` (null unless a direction edge was measured),
`edge`, `range_ok`, `base_ok` (the past share beat 50/50 on the test), `judge` (`few`: under 10 separate test periods), `record` and `note`. Stock and coin analysis carry the same
object under `horizons`, or null. Fitted numbers: `config/horizons/*.json`, written by `scripts/research/horizons/`.

`floor`, on each item here, in the `horizons` of the stock and coin analysis and on `/api/symbol-details` for US stocks, is the price it should not
close below on a date (`src/lemma/brief/floors.py`): `{rows, broke, tested_on, made, why}`. A row has `label`, `until`, `low` (price), `pct`, `held` (percent
of tries in the test), `when_wrong` (average change when the floor failed), `tries`, `worst_year` and `worst_held`. Spans whose promise failed the test are
in `broke`, never in `rows`; with no rows, `why` says that there is no reliable floor. Fitted numbers: `config/round22/price_floors.json`, written by
`scripts/research/round22/wire_price_floors.py`; refit each January.

### `GET /api/commodity-picks`
The ranking of 24 commodities on the Brief's World page: `config/round22/commodity_picks.json` as it is, plus `expired` (true after `until`). It is a
dated list, not a live feed: the app does not load the export sales, grain inspections and gas storage it needs. Remade by hand with
`scripts/research/round22/wire_commodity_picks.py`.

### `GET /api/brief/call` · `GET /api/brief/simulation?days=21`
The IHSG direction call and the Monte Carlo market simulation (`src/lemma/brief/predict.py`, Brief → IHSG call).
No AI; Yahoo daily bars, cached on disk for 3 hours and in the API for 15 minutes; an unfinished daily bar is never used.
- `call`: `horizons[]` (`next`, `after`, `week`), each with an `evening` (16:30) and a `morning` (08:45) reading:
  `call`, `p_up`, `edge` (true only when the Monte Carlo interval of its edge over "always up" is above zero), `record`
  (out-of-sample from `test_from`: `hit`, `always_up`, `tiers`, `big_days`, `by_year`), `monte_carlo`, `drivers`.
  `night_in` says whether a US session newer than the last IHSG close exists; `if_night` shows the 08:45 call for US
  nights of −2% to +2%; `largest_moves` lists the 12 largest moves of the test period with the model's reading.
- `simulation` (`days` 5 to 63): `bands` (5/25/50/75/95th percentile index level per day), `at` (odds by horizon),
  `touch`, `crash_day`, 40 `sample` paths, and `check` (how its 5-session bands held when rerun at past dates).
- The saved brief gains `story` (`src/lemma/brief/story.py`): summary, `why` (outside links and the local share),
  `stance`, `candle`, `structure`, `levels` (with `reach_1d`, `reach_5d` from the simulation), `scenarios`.

### `POST /api/brief/week/thesis[?again=1][&retry=1]`
The written thesis of the newest finished week, and the World Desk run that writes it: `{week, thesis: {markdown, path, saved_at, by_desk} | null,
key, problem}`. Without a thesis it starts a run (ten agents, about a quarter of an hour of the Claude plan) and answers its `key` for
`GET /api/bots/live/<key>`; a run going on is joined. Nothing starts while the newest finished week has no report yet. After a run that failed
or was stopped, `problem` says why and nothing starts until `retry=1` (Try again), which never replaces a thesis. `again=1` (Rebuild on a finished
week) does replace one the desk wrote, never a note of the user's own. A run cut off by closing the app starts over once.
### `GET /api/brief[?date=2026-11-23][&refresh=1]`
The IDX end-of-day brief (`src/lemma/brief/build.py`, Brief screen): built by code from free data with no AI, as
saved in `data/briefs/<date>.json`. Without `date` it returns the newest one. `refresh=1` fetches the newest bars and
rewrites the newest brief (10 to 60 seconds). The API process also writes each day's brief by itself after the close
(`brief/daily.py`, weekdays from 16:35 Jakarta; `LEMMA_NO_SCHEDULER=1` turns that off).
Everything in a brief was known at 16:30 Jakarta on its date: the same day's US session is not in it.
- `status`: `validated` is true only when the pick rules pass `config/risk.yaml → backtest_gates` out of sample.
  Until then the picks are a ranked watchlist with measured odds, paper only.
- `index`: the composite's close, levels (`supports`, `resistances`), `range_next` (bounds built to hold the next
  session's low and high 50% and 80% of the time), `bias`, `scenario`, 130 daily candles with MA20 and MA50.
- `breadth.history`: the share of all IDX stocks above their own 20- and 50-day average (percent) for up to 120 sessions to the
  brief's date. Read from the breadth table at request time, so it is not in the saved file.
- `morning_check`: how the composite's next session went after each kind of US night (S&P 500 buckets), from the
  sessions before this one. `night_known`: the S&P 500's move after this brief, once that US session has closed.
- `outside`: the last close of each outside market that was final at 16:30 Jakarta (`bar_date` says which).
- `foreign`: foreign buy, sell and net from the exchange's daily summary (www.idx.id), in rupiah as shares × close
  (a proxy), 20 sessions of history and the top net buyers and sellers. `null` when those summaries are not loaded.
- `breadth`: advancers, decliners, share above MA20 and MA50, value traded against its 20-session average.
- The newest brief's picks are the Screener's own IDX scan (`pick_rules.source: "screener"`, D-113); replays of past
  days use fired entries from graded strategies (`"strategies"`). Screener picks add `fired` (false = still setting up,
  never counted in `live`), `met` / `total`, `analysis` (`verdict`, `needs`, `optional`, `wrong`, `reads`, `do`, `bar`)
  and, for intraday, `chart` (hourly candles in Jakarta time). Daily picks use their `stocks` entry's chart. In the
  newest brief, `status.validated` also needs at least one pick, every entry on, and every strategy graded A or B.
- Screener picks also carry `fundamentals` (`research/fundamental.py`, D-159): `answer` (Yes / Partly / No / Not enough
  data) with `score` (mean of 1-5 checks), `summary`, `outlook` (next months from the newest quarter against a year
  earlier, next years from the fiscal-year record), `tiles`, `dims`, `flags`, `events`, `rules`, `note`, `sources`,
  `errors`; or `{error}` when Yahoo has no statements. Today's statements, so replays of past days have none. A
  reading aid: it never filters, ranks or sizes a pick (D-092).
- `picks.intraday` / `picks.swing`: each with `plan` (entry reference = the close; the real entry is the next open,
  and `stop_dist` / `target_dist` move with it), lots and loss at the stop from `portfolio.risk.plan`, an estimate
  of the holding time, the thesis and the strongest case against.
- `risk_map`: tickers per tier (priority, speculative, wait, defensive).
- `stocks`: one page per stock: levels, flow label, view, strategy, candles, and `drawings` in the chart's own
  shape format (support and resistance rays, Fibonacci, trend line, XABCD pattern, the pick's position box).
- `scorecard`: the day-by-day backtest (`python -m lemma brief-backtest`): in-sample and out-of-sample hit rates
  for the range and direction, pick statistics under three cost models, tier results and the gates.
- `dates`: saved brief dates, newest first. Errors: 404 when no brief is saved, 422 for a malformed date, 502 when
  a refresh fails.

### `GET /api/usage`
How much of the Claude plan the bots run on (Decision Log D-008) is used: the weekly window and the
five-hour window. Reading it never starts a model turn. Ported from Lectern's `server/llm/usage.js`.

```json
{"claude": {
  "weekly": {"used_percent": 31.0, "resets_at": "2026-11-25T12:59:59Z"},
  "five_hour": {"used_percent": 50.0, "resets_at": "2026-11-23T14:09:59Z"},
  "checked_at": "2026-11-23T11:59:31Z", "stale": false, "detail": ""}}
```

- `used_percent` is 0 to 100, the share **used**. A window the plan does not report is `null`, never
  `0`; `resets_at` can also be `null`. Show `null` as a dash, not as an empty ring.
- `checked_at` is when the reading was taken (UTC), `null` when there is none.
- `stale: true` means the fresh read failed and this is Claude Code's older local reading; `detail`
  then says so in a sentence. With no reading at all both windows are `null` and `detail` says what to
  do (for example "Sign in to Claude Code to see your plan usage."). `detail` is `""` when all is well.
- Where it comes from, in order: Claude Code's own reading in `~/.claude.json` when under 110 s old;
  otherwise Anthropic's usage endpoint, using Claude Code's saved sign-in
  (`~/.claude/.credentials.json`, else the macOS Keychain entry "Claude Code-credentials"). The sign-in
  is never refreshed or written, never sent anywhere but `api.anthropic.com`, and never appears in a
  response or error. Redirects are refused.
- Cached for 110 s; calls that arrive together share one read. Poll it every two minutes at most.
- Always 200. The endpoint and the local file format are Anthropic's and may change.

### `GET /api/agent-map`
The whole agent framework as laid-out node graphs: the same JSON that `scripts/agent_canvas.py`
embeds in `docs/agent-canvas.html`, built by the same function (`build_payload`), so the canvas and
this route cannot drift. About 210 KB. It is rebuilt on every call, so edits to `agents/`,
`workflows/` or `config/tools.yaml` show up at once.

```json
{
  "generated_at": "2026-11-23 11:30 UTC",
  "root": "/absolute/path/to/the/repo",
  "canvases": [
    {"id": "workflow:new-position", "group": "Workflows", "title": "…", "subtitle": "…",
     "file": "workflows/new-position.yaml",
     "nodes": [{"id": "n1", "kind": "trigger", "label": "Run manually", "x": 60, "y": 80, "w": 220, "h": 80,
                "info": {"type": "Trigger"}}],
     "edges": [{"from": "n1", "to": "n2", "type": "main"}]}
  ],
  "avatars": {"research": "data:image/png;base64,…"}
}
```

- `canvases`: one `overview`, one `bot:<id>` per bot, one `workflow:<id>` per workflow. `group` is
  `Overview`, `Bots` or `Workflows`.
- `nodes[].kind`: `trigger`, `agent`, `router`, `workflow`, `bot`, `sub`, `gate`, `merge`, `output`,
  `vault`, and the attachments `model`, `tool`, `memory`, `parser` (these also carry `"layer"`).
  `x`, `y`, `w`, `h` are pixels in the canvas's own coordinate space.
- `nodes[].info` holds only the fields that apply: `type`, `description`, `bot`, `model`, `file`,
  `prompt` (an excerpt), `inputs`, `outputs`, `subagents`, `tools` (`[{id, desc}]`), `step` (the
  workflow step id the node belongs to), `steps`, `link` (`bot:<id>` or `workflow:<id>`, the canvas
  to open), `condition` and `on_fail` (gates), `conditions` (the router), `impl`, `status`, `markets`
  (tools), `used_by`, `note`, `icon`.
- `edges[].type`: `main`, `fail` (a gate's false branch) or `attach`. Optional: `label`, `port` and
  `ports` (which output of a gate or router), `attach` and `layer` (the attachment kind).
- `avatars`: bot id → data URI, only for bots with a picture of your own (`ui/assets/bots/<id>.png`).
  It is normally `{}`: the app draws the bots itself (`ui/src/cabin/`).

### Quant: `GET /api/quant/*`
The Quant section (the tab that replaced Heatmap). No AI, free sources only, each cached in process. A source that
fails or has no data answers **502 with the reason in `detail`**; an unknown asset or market is 404. Percentages are
plain numbers (2.5 = 2.5%). Code: `src/lemma/quant/`.

| Route | Returns | Source | Cached |
|---|---|---|---|
| `/api/quant/meta` | asset keys, COT markets, option underlyings, horizons | config in code | no |
| `/api/quant/distribution?asset=NQ` | histogram of the last 1,500 daily returns, the matching normal curve, σ, skew, excess kurtosis, share beyond 2σ and 3σ, last day's percentile | Yahoo daily closes | 15 min |
| `/api/quant/returns` | every asset's change over 1D, 1W, 1M, 3M, YTD, 1Y (calendar offsets back from its own last close) | Yahoo daily closes | 15 min |
| `/api/quant/world-markets` | each economy's main stock index (38, `quant/data.py` MARKET_OF) over the same six horizons, rows keyed by ISO alpha-3 `country`; the World map's Markets layer | Yahoo daily closes | 15 min |
| `/api/quant/seasonality?asset=ES&years=15` | average by month, month-by-year table, the average year against this year by day of year, weekday averages. `years` 5 to 40 | Yahoo daily closes | 15 min |
| `/api/quant/cot` | speculators' net position, weekly change and 3-year COT index in 11 futures markets | CFTC public reporting (Socrata) | 6 h |
| `/api/quant/cot/{key}` | every trader group in the Legacy report and in the market's second report (Traders in Financial Futures, or Disaggregated for gold, silver and oil), plus 156 weeks of net positions | CFTC | 6 h |
| `/api/quant/rates` | Treasury par curve by week for 2 years (`curve.z[week][maturity]`), headline yields with 1-year change in bp, and a table of yields, spreads, real yield, breakeven and volatility indices with their place in the 1-year range | US Treasury daily CSV; Yahoo for ^VIX, ^VIX3M, ^VVIX, ^MOVE, ^SKEW | 1 h |
| `/api/quant/vol?asset=BTC` | implied volatility by expiry and moneyness (`expiries[i].iv[j]`, null where no strike is quoted), the same on the `sigma` axis (`expiries[i].sig[j]`: strikes in standard deviations from the forward), each expiry's forward `fwd` and years `t`, at-the-money values, skew, `source`. `asset` = BTC, ETH (0.60–1.40 moneyness, 10% skew) or NDX (0.80–1.20, 5%); the route's default is NDX | Deribit public API (BTC, ETH); Yahoo option chains (NDX) | 10 min |
| `/api/quant/vix` | VIX family now (`now.VIX`, VIX9D, VIX1D, VIX3M, VVIX, VXN, SKEW), `handle`/`mood`, `term_ratio`, `rv21`, `implied_move`, two years of `series` (VIX, VIX3M, VVIX, RV21, TERM), `stats` (handle table since 1990, variance premium, hit rates) | Yahoo daily closes of the Cboe indices | 15 min |
| `/api/quant/range?asset=NQ` | Next session's high-low range forecast (`median`, `band80`, `today` in % and points), the model used, `oos` (error and gain against the naive forecast per model, band coverage), `clustering` (one-day correlations), `contracts`. Assets: NQ, NDX, ES, SPX, RTY, GC, CL, BTC, IHSG. Yahoo daily bars, 15 min cache |
| `/api/quant/range/size?asset=NQ&equity=50000&stop_pct=50&contract=MNQ&risk_pct=1` | Position size from that forecast: stop = `stop_pct` % of the range, size = risk ÷ stop, cut to `risk_per_trade_pct` and `max_position_pct` in `config/risk.yaml`. `rows` for the band's low, the median and the band's high; `checks`, `ok`, `not_checked`. 422 on bad input |
| `/api/quant/gex?asset=NDX` | dealer gamma exposure by strike ($ per 1% move; calls +, puts − by the dealer assumption), `total`, `zero_gamma`, `call_wall`, `put_wall`, `top_oi`, `live`. `asset` = SPX, NDX or QQQ; expiries to 60 days, strikes ±8% of spot. 502 when Yahoo has blanked open interest and no US-hours snapshot is saved yet | Yahoo option chains (OI from the prior close) | 10 min |
| `/api/quant/heston?asset=BTC` | Heston fitted to the option surface (`asset` = BTC, ETH, NDX; shares the `/api/quant/vol` fetch): `params` (kappa, theta, sigma, rho, v0), `vol_now`, `vol_long`, `half_life_days`, `feller`, `at_limit`, `fit` (RMSE in vol points against `flat_rmse`, one volatility per expiry), `density` (`z[day][price]` = % chance per 1% of spot, prices as `moneyness` x spot), `cone` (5/25/50/75/95% prices and odds of a 10% drop or rise against a bell curve, by days ahead). Risk-neutral, not a forecast | same quotes as `/api/quant/vol` | 10 min |
| `/api/quant/models?asset=ES` | `garch`: GARCH(1,1) parameters, forecast volatility for 1 to 63 sessions (`term`), 2 years of fitted against realised volatility, `implied` (VIX for ES, VXN for NQ) and `oos` (error in vol points over the last 30% for GARCH, 'last 21 sessions repeat' and the implied index). `jumps`: Merton fit (jump days a year, size, share of variance) and `tails` (days a year beyond 2 to 5 sigma: seen, jump model, bell curve). Any `meta.assets` key | Yahoo daily closes | 15 min |
| `/api/quant/meanrev?index=VIX` | Ornstein-Uhlenbeck fit on the log of VIX, VIX3M, VVIX or VXN: `half_life_days`, long-run `mean`, `z`, 2 years of `series`, the 63-session `forecast` (`mid`, `lo`, `hi` = 10th to 90th percentile) and `oos` (error in points against 'it stays where it is') | Cboe indices via Yahoo | 15 min |
| `/api/quant/macro` | `items`: net liquidity, high-yield OAS, Baa spread, real 10-year yield, broad dollar, 10y-3m and 10y-2y slope, each as known on the day (publication lag applied) with `last`, `chg_4w`, `chg_13w`, 3-year `lo`/`hi`/`pos` and weekly `series` | FRED (12 h disk cache) | 1 h |
| `/api/crypto/liquidations?symbol=BTCUSDT&days=30` | ESTIMATED liquidation map: `bins` (USD of longs / shorts per 0.1% price bin within ±10%), five largest `long_clusters` / `short_clusters` with `dist_pct`, `leverage` mix and `mm` assumed, last 288 five-minute `candles`. `symbol` = BTCUSDT, ETHUSDT or SOLUSDT; `days` 7–180 | Bybit public v5 API (5-min open interest and klines), cached in `data/cache/liq/` | 5 min |
| `/api/quant/countries` | 8 annual indicators for 173 economies since 1995, as `series[iso3][key] = [[year, value], …]` | World Bank open data | 24 h |
| `/api/quant/sectors` | IDX sectors: cap `weights` by year, `contribution` to the cap-weighted market return (`full`, each year, `last20`, `last60`, with a `market` total), `variance_share` per sector, `top_stocks` that move the index, `beta_updown`, `breadth` by sector, `validation` against the real IHSG. Descriptive, no forecast (vault: Sector Contribution) | www.idx.id daily files and company profiles (IDX-IC sector) | 15 min |
| `/api/quant/calendar` | this week's releases: title, currency, time (unix s), impact, forecast, previous | Forex Factory weekly export | 1 h |

- **Assets** (`meta.assets`): NQ, ES, RTY, IHSG, XAU, XAG, WTI, DXY, EURUSD, USDJPY, USDIDR, BTC, ETH. Indices are the
  cash index (^NDX, ^GSPC, ^RUT, ^JKSE); metals and oil are the front future. The last bar can be today's, unfinished.
- **Seasonality** averages full calendar years only; the current year is returned beside them (`path.now`, the first
  row of `table`), never inside them. `best` / `worst` are month indexes, 0 = January.
- **COT index** = where the latest net position (long − short, spreads left out) sits in its own range over 26 or 156
  weekly reports: 0 most short, 100 most long. Positions are counted on Tuesday and published on Friday.
- **Volatility surface**: implied volatilities are solved here from bid/ask midpoints (Black-76, forward and discount
  factor from put-call parity), not taken from Yahoo. Yahoo serves option quotes while the US market is open and for
  some hours after the close, then blanks them. Each surface built from live quotes is saved to
  `data/cache/quant/vol-NDX.json`; while Yahoo has none the route returns the saved one with `"live": false`, and
  `fetched` is the time the quotes were read. A thread started with the API rebuilds it every 30 minutes. With no
  saved surface yet the route is a 502 that says so.
  BTC and ETH come from Deribit (`get_book_summary_by_currency`, one request, quoted around the clock, `"live": true`).
  Deribit gives each expiry's forward, so no parity fit; its prices are in the coin and price × forward is USD, with a
  discount factor of 1. Expiries under 5 days are left out; time to expiry is exact (Deribit expires at 08:00 UTC).
- **Not available for free, so not here:** credit spreads and anything else from FRED (it refuses scripted requests
  without an API key), IMF projections (imf.org refuses scripted requests; the free mirror stops at April 2025), the
  actual print of a release and any history of past releases (the calendar export has neither).

### `GET /api/atlas`
The Brain Atlas: the app's knowledge as one graph (`src/lemma/atlas.py`, D-040).
```json
{"regions": [{"key": "frontal", "name": "Frontal", "sub": "Decisions · Roadmap", "count": 41}, …],
 "nodes": [{"id": "decision:D-039", "label": "D-039 · …", "region": "frontal", "kind": "decision",
            "path": "vault/90-Decisions/Decision Log.md", "sub": "accepted", "links": 3}, …],
 "edges": [[0, 17], …], "built": 1795540000}
```
- **Nodes** (`kind`): `note` (every vault note except `_templates/`), `decision` (each `## D-NNN · title` of the
  Decision Log), `bot`, `subagent`, `workflow`, `tool` (the registry), `strategy` (`strategies/**/*.yaml`, not
  `_template`), `dsl` (every DSL function), `feed` (each feed in `config/news.yaml`). Ids are `kind:key`.
- **Edges** are references found in the files: note wikilinks (by file name or alias; embeds skipped), decision
  wikilinks, the Decision Log to each entry, bot → subagents / tools / delegates / `reads_vault` notes, subagent →
  tools, workflow → the bots and subagents its steps call, strategy YAML → DSL functions it calls, strategy note →
  its YAML (`yaml:` or `code:`), concept note → every DSL function its `detector:` names, feed → Data Sources.
  Wikilinks in frontmatter count (`strategy: "[[…]]"`); a link that matches no note falls back to a strategy YAML
  whose `name:` matches; the Decision Log's own links are its preamble only. `edges` are index
  pairs into `nodes`; `links` is each node's degree.
- **Regions**: frontal (Decision Log, entries, Roadmap, Dev Board), parietal (10-Strategies, strategy YAMLs, DSL,
  tools), temporal (bots, subagents, workflows), occipital (20-Markets, 30-Research, 80-Data-Sources, feeds),
  cerebellum (40-Backtests, 50-Journal, 05-Inbox, 60-Portfolio), stem (Home, 00-System, `type: moc` notes).
- Rebuilt only when a source file is added, removed, moved or edited (a digest of paths and mtimes: a stat walk of
  about 5 ms); a build takes about 0.6 s, the first after start about 1–2 s. A note with broken frontmatter, or a
  broken `config/news.yaml`, never fails the route: the note stays with its links, the feeds drop out.

### `GET /api/strategies/source?spec=strategies/x.yaml` · `PUT /api/strategies/source`
The strategy file's text, and a checked save (the Tester's Edit popup; rename = a new top-level `name:`). PUT
`{spec, text}` is refused with 400 `{"detail": {"message", "errors": [...]}}` unless the YAML parses, loads as a strategy,
every rule evaluates on synthetic bars, and no other strategy has the name. The old text goes to
`data/cache/strategy-backups/<stem>-<time>.yaml` first; the new text replaces the file in one step. The path never changes
(saved results, grades and the Screener journal key on it). `spec` goes through the same guard as every route: a `.yaml`
inside `strategies/`, not a `_` file.

## Static UI
If `ui/dist/index.html` exists, the app serves it at `/` (and the built assets beside it), so the
desktop app needs one origin and no CORS.
