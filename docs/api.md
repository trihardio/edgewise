# Terminal API

The FastAPI app in `src/edgewise/api/app.py` serves the terminal UI. Start it with `make api`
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
  "name": "Edgewise",
  "display_timezone": "Asia/Kuala_Lumpur",
  "base_currency": "IDR",
  "execution": {"mode": "paper", "live_enabled": false},
  "timeframes": ["15m", "1h", "4h", "1d", "1w"],
  "watchlist": [{"symbol": "BINANCE:BTCUSDT", "market": "crypto", "ticker": "BTCUSDT"}],
  "markets": {
    "idx": {"name": "Indonesia Stock Exchange", "tz": "Asia/Jakarta", "currency": "IDR", "lot_size": 100},
    "us": {"name": "US Equities", "tz": "America/New_York", "currency": "USD", "lot_size": 1},
    "crypto": {"name": "Crypto", "tz": "UTC", "currency": "USDT", "lot_size": 0}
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

```json
{"symbol": "BINANCE:BTCUSDT", "tf": "4h", "source": "binance",
 "candles": [{"t": 1763870400, "o": 1.0, "h": 1.0, "l": 1.0, "c": 1.0, "v": 1.0}]}
```

`source` is `binance` (or another ccxt venue), `yfinance`, or `synthetic`.

### `GET /api/quotes?symbols=A,B,C`
Last price and change against the previous daily close. One bad symbol does not fail the rest.

```json
{"quotes": [{"symbol": "IDX:BBRI", "last": 4310.0, "prev_close": 4340.0, "change": -30.0,
             "change_pct": -0.69, "t": 1763870400, "error": null}]}
```

### `GET /api/strategies`
```json
{"strategies": [{"path": "strategies/examples/ema-pullback.yaml", "name": "EMA Pullback (example)",
                 "market": "crypto", "symbols": ["BINANCE:BTCUSDT"], "timeframe": "4h", "status": "idea"}]}
```

### `GET /api/backtests`
Saved results, newest first.

```json
{"backtests": [{"id": "ema-pullback-example__BINANCE-BTCUSDT__4h", "name": "EMA Pullback (example)",
                "spec": "strategies/examples/ema-pullback.yaml", "symbol": "BINANCE:BTCUSDT", "tf": "4h",
                "period": "2023-01-01 → 2026-11-23", "verdict": "iterate", "gates_passed": 1,
                "gates_total": 6, "ran_at": 1763870400, "synthetic": false}]}
```

### `GET /api/backtests/{id}`
The full result (below). 404 if the id is unknown.

### `GET /api/backtests/{id}/monte-carlo?scope=oos|all&runs=2000`
Bootstrap of a saved result's trades: the R list is resampled with replacement `runs` times (200–10,000, default
2,000, seed 11) and equity compounds the spec's `risk_per_trade_pct` per 1R. `scope=oos` (default) uses the
out-of-sample trades, the set the `monte_carlo_dd95_max_pct` gate judges, so `dd.p95` equals the figure in the
improve report. All values are % of starting equity. Computed on request from the saved JSON (`backtest/montecarlo.py`),
no cache. 404 if the id is unknown, 422 for a bad `scope` or `runs`.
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
              "target": 1.0, "qty": 1.0, "pnl": 1.0, "r": 1.0, "bars": 3, "reason": "stop", "score": 0.0}],
  "report": "vault/40-Backtests/2026-11-23 EMA Pullback (example) BINANCE-BTCUSDT 4h.md"
}
```

`stats` keys are the ones `edgewise.backtest.metrics.stats` returns. `equity` is thinned to at most
1500 points. `verdict` is the engine's own word: `forward-test`, `iterate` or `reject`.

### `POST /api/plan`
Sizes a trade and checks it against `config/risk.yaml`. It never sends anything anywhere.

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

### `GET /api/bots`
```json
{"bots": [{"id": "research", "name": "Research Analyst", "role": "…",
           "subagents": [{"name": "technicals", "description": "…"}]}]}
```

### `POST /api/bots/{id}/run`
Body: `{"task": "…"}`. Runs the bot through the local Claude Code CLI on the Claude subscription
(`edgewise.core.claude_cli.run_bot`). It can take minutes. Returns `{"ok": true, "result": "…markdown…",
"duration_s": 42.0}`.

### `POST /api/bots/{id}/stream`
Same body as `/run` (`{"task": "…"}`), but the answer is a stream of JSON lines (`application/x-ndjson`) while the bot works. The
Desk draws its live view from it. Events, in the order they can arrive:
- `{"type": "start", "bot", "model", "team": [subagent names]}`
- `{"type": "step", "id", "tool", "kind", "label", "detail", "sub"}`: a tool call started. `kind` is `search`, `crawl` (a web page or
  fetched data), `read`, `scan`, `write`, `delegate` (asking a teammate), `plan`, `compute` or `tool`; `sub` is the teammate doing it, or null.
- `{"type": "step_done", "id", "ok"}`
- `{"type": "think", "sub"}` and `{"type": "say", "chars", "sub"}`: the bot is thinking, or writing (only the length, never the text).
- last: `{"type": "result", "ok", "result", "duration_s", "cost_usd"}` or `{"type": "error", "status", "message"}` (502 failed, 504 timed out).
Closing the connection stops the run. Unknown or disabled bot: 404 before any event.

### `GET /api/heatmap?market=us|idx|crypto`
One tile per symbol for a treemap: sized by `size`, coloured by `change_pct`, grouped by sector.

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
### `GET /api/news/{group}?limit=60`
Free headlines for `us`, `idx` or `crypto` (`src/edgewise/data/news.py`, feeds in `config/news.yaml`), newest first,
deduplicated by link and title. No model reads them, so they cost no Claude tokens. Cached 60 s per group with
stale-while-revalidate: past a minute the last result returns at once and one background fetch refreshes it.
`tags` lists the watchlist symbols (`config/markets.yaml`) a title names: the ticker in capitals, or the company or
coin name. `sources` reports each feed's item count and its error, if any. Unknown group: 404.
```json
{"group": "idx", "name": "IDX stocks", "fetched_at": 1795454146, "refresh_seconds": 60,
 "sources": [{"name": "IDX Channel", "count": 10, "error": null}],
 "items": [{"id": "c8b7b1d418ab", "title": "…", "url": "https://…", "source": "IDX Channel",
            "published": 1795453700, "summary": "…", "tags": ["IDX:BUMI"]}]}
```
The bots use the same data from the command line: `python -m edgewise news us|idx|crypto`, `news SYMBOL --hours 72`
(Google News plus the feeds) and `python -m edgewise fundamentals SYMBOL` (Yahoo via yfinance: statements, ratios,
valuation, next earnings), all JSON.

### `GET /api/agent-files?path=` · `PUT /api/agent-files`
The workflow map's editor (`src/edgewise/core/agent_files.py`). Only `agents/**/*.yaml`, `agents/**/*.md` (not
`_schema`) and `workflows/*.yaml`; anything else is 403. GET returns `{path, text, hash}`. PUT takes
`{path, text, base_hash}` and saves only if the file still has that hash (else 409), it parses (else 422), and the
registry gains no new error (else 422 with `detail.errors`, and the file is restored). After a save it rebuilds the
Agent Map note and the Agent Canvas, returning `{path, hash, warnings}`.

### `GET /api/screener?group=crypto|idx|us&venue=binance|bybit`
The Screener screen's table (`src/edgewise/screener/`, UI `ui/src/views/ScreenerView.tsx`), in the shape of Orion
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
  `vlt_1h` (last hour's high-low range as % of its low), `spark` (49 closes, every 30 min over 24 h).
  Calls per rebuild: all-symbol tickers and funding, plus 1–3 new candles per symbol (289 on the first load);
  open-interest history at most every 5 min. Binance stays near 600 weight/min (limit 2,400).
- **idx / us**: LQ45 or S&P 500 plus the watchlist, one batched Yahoo download of a year of daily bars. Columns:
  `last`, `chg_1d` / `chg_5d` / `chg_1m` (1 / 5 / 21 sessions), `gap`, `volume`, `lots` (IDX), `value`, `rvol`
  (vs 20 sessions), `vlt` (ATR 14 as %), `from_high` (vs 52-week high, dividend-adjusted), `spark` (30 closes).
  No intraday columns. `behind` lists tickers whose newest session Yahoo sent without prices (they keep their
  last close; `session` is that date). `missing` lists tickers Yahoo returned nothing for after one retry.
- Errors: 422 for an unknown group or venue; 502 when no table could be built.

### `GET /api/symbols?q=btc&limit=12`
Type-ahead symbol search (`src/edgewise/data/symbols.py`, used by `ui/src/components/SymbolInput.tsx` and the ⌘K
search) over free lists: USDT spot pairs and USDT perpetuals (`BTCUSDT.P`, TradingView's notation) on Binance and
Bybit, from each venue's market list via ccxt (cached a day) with Binance's coin names, plus LQ45 and the S&P 500
from `config/universe/`. Order: exact ticker or coin ("btc" → BTCUSDT, "pepe" → 1000PEPEUSDT.P too), ticker prefix,
a word of the name ("bank" → BBCA), then contains; ties put watchlist symbols first, then shorter tickers. A prefix
limits the market (`IDX:BB`) or the venue (`BYBIT:ETH`); a trailing `.P` keeps perpetuals only (`sol.p`). `q` 1–24
characters (422 otherwise), `limit` 1–50. A venue that fails to list is left out and retried after 5 minutes.

Perpetuals chart and quote like any pair, but `POST /api/backtests` refuses them (422) until funding payments are
modelled: a perp backtest without funding would leave out a real cost.
```json
{"results": [{"symbol": "BINANCE:BTCUSDT", "ticker": "BTCUSDT", "name": "Bitcoin", "market": "crypto"}]}
```
### `GET /api/snapshot?symbol=IDX:BBCA`
The Home quote panel (`ui/src/home/QuotePanel.tsx`), computed from about 420 days of **daily bars only**, the same
free data the chart loads (`src/edgewise/data/snapshot.py`). There is no order book, running trade, broker or
foreign-flow data: those need a paid exchange feed. Cached 60 s.
- `stats`: the last daily bar against the one before. `lots` is IDX only (volume ÷ lot size). `value_est` is
  volume × typical price, an estimate. `avg_volume_20` covers the 20 sessions before the last bar; `rel_volume`
  is the last bar's volume against it (a session still trading reads low). `atr_14` uses Wilder smoothing.
- `limits` (IDX only): ARA / ARB from `config/markets.yaml → idx.auto_rejection` and `tick_size_bands`, snapped to
  the price grid (ARA down, ARB up). `session` uses the previous close as reference (for while the last bar's
  session trades), `next` the last close (for once it has closed). `stale` is true after `valid_until`.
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
- `avatars`: bot id → data URI, only for bots whose sprite file exists (`ui/assets/bots/<id>.png`).
  It is `{}` until sprites are drawn.

## Static UI
If `ui/dist/index.html` exists, the app serves it at `/` (and the built assets beside it), so the
desktop app needs one origin and no CORS.
