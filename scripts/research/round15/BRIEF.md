# Round 15: crypto low-timeframe strategies, and every existing strategy improved (written by the lead, 2026-12-13)

Repo: `.`. Python: `.venv/bin/python`. Owner: Rassam. Paper trading only.

## What Rassam asked (2026-12-13, his words)
"create multiple strategies, multiple entries for crypto trading in low time frame. This is minutes to hours max. ...
gather all information, data, and your knowledge to create these strategies, and then ... do multiple rounds of testing
and back testing and everything else, Monte Carlo simulations ... improve this so it can actually be usable for me and I
can be profitable using these strategies and entries. I also want to improve all of the existing strategies, and I want
you to make your own strategy from the knowledge gained ... I will be very, very, very disappointed if you get small
results, small changes, or even none at all."

## The honest starting point (read before you design anything)
- Crypto intraday has failed in rounds 3, 4, 5, 6, 10, 11, 12, 13 and 14 (millions of versions; none passed). Read
  `vault/30-Research/Crypto research ledger.md`: Table A (every family), Table C (spent windows), List E (open ideas),
  List F (why things fail). Read the round 12, 13 rows at its top. The four causes that killed most intraday rules:
  F4 costs against small moves (0.14% majors / 0.30% alts round trip vs a 0.32% average 1h BTC move), F1 the regime
  not the entry, F5 the edge fades after 2024, F6 best-of-a-big-search is luck.
- So a new LTF rule must attack those causes by design: trade only where the expected move is several times the round
  trip cost (volatility or event states), use information price bars do not carry (open interest, taker flow,
  liquidation proxies, announcement timestamps), and be scored inside regimes.
- What passes today: Listing Decay Short (D-152), Delisting Notice Short (paper, unpassed, D-173), V36 options condor
  (paper route, D-190). The crypto fast-bear label (BTC 30-day return < -15%, `src/edgewise/data/regime.py`
  `fast_bear`) and the shared regime label (`scripts/research/round14/regimes.py`, `regimes_crypto.csv`) exist.
- A faked pass is worse than none. Rassam wants a change to the app; the paper route (below) is how a new, honest,
  not-yet-proven rule reaches the app. Never loosen a gate to manufacture a pass.

## Data on disk (measured 2026-12-13 by the lead; verify spans yourself before use)
- `data/cache/round13_crypto/perp_1m/{BTC,ETH}USDT.parquet`: Binance USDT-M perp 1m bars 2020-01-01..2026-12-10,
  columns open high low close volume quote_volume trades tb_quote (taker buy quote). Raw monthly zips in `raw/`.
- `data/cache/binance_vision/perp_15m/*.parquet`: 60 coins, 15m perp bars 2020-10..2026-10-31, with `taker`.
- `data/cache/binance_vision/perp_1h/*.parquet`: 657 perps, 1h bars to 2026-10-31, with `taker`.
  `perp_coin_symbols.json`, `perp_members_100.json`, `pit_top100.json`, `pit_top250.json`: point-in-time lists.
- `data/cache/binance_vision/hourly/metrics_BTCUSDT.parquet`: BTC 5-minute open interest (`oi`), top-trader and
  all-account long/short ratios, 2020-09..2026-10. `metrics/<COIN>/` holds sampled daily metric files for 280 coins.
- `data/cache/binance_vision/funding/*.parquet`: funding history, 465 perps. Round 13 has more in `round13_crypto/funding*`.
- Event data: `data/cache/binance_announcements`, `round10_event_shorts`, `round11_korean_notices` (Upbit timestamps
  to the second), `round12_delist` (Bybit, OKX notices). Their round scripts are under `scripts/research/crypto_round1*`.
- Free public downloads are allowed (data.binance.vision klines, aggTrades, metrics, fundingRate, premiumIndexKlines;
  Binance/Bybit/OKX public REST). No logins, no keys, no spoofing a site that refuses scripts (use an open source).
  Cache what you fetch under your own folder (`data/` inside it). Check bar sanity (flat bars, zero opens, gaps by year)
  before trusting any set; remember a cache can store an API refusal sent as HTTP 200.

## Splits for this round (fixed by the lead)
- Low-timeframe crypto: **design = bars before 2023-01-01**; **validation = 2023-01-01 to the latest bar**, scored as a
  whole AND per calendar year (2023, 2024, 2025, 2026) as a walk-forward read. The validation years were read by earlier
  rounds for OTHER rules; say so in the report. There is no clean holdout left: the paper forward test is the held-back
  test (rule C below).
- Regime-first: score every rule inside the shared label (bull / mixed / bear) and inside the fast-bear label, in
  design and validation. A rule may be gated to the regimes where its DESIGN numbers were good; the gate must be chosen
  on design only and reported both ways.
- Daily rules (W4, W5): keep round 14's episode splits (`scripts/research/round14/BRIEF_COMMON.md`).

## Costs (fixed)
`config/markets.yaml`: perp taker 0.05% a side (Bybit 0.055%); slippage majors 2 bps, alts 10 bps, memecoins 100 bps a
side; funding from the real funding files for every stamp crossed (fall back to 0.01%/8h only where none exists, and
say so). Every result at 1x and 2x costs. A maker (limit) entry may use 0.02% fee only if the bar trades THROUGH the
limit by at least one tick; count unfilled orders as 0R and report the fill rate; adverse selection shows up honestly
that way. Entries happen at the next bar's open after the signal bar closes, plus your stated latency (at least 1 bar
on 1m data for anything announcement-driven).

## Method (fixed, every workstream)
1. **Prereg before results**: `PREREG.md` in your folder (families, versions, cells, splits, pass rule), sha256 in
   `PREREG.sha256`. Deviations go in `DEVIATIONS.md` with the reason, before you look at the affected result.
2. **No lookahead.** Signals use only bars closed at decision time; swing points need confirmation bars; resampling
   uses closed bars only (label = bar start, include the whole bar before use). Test one signal for causality by
   truncating the data at the signal bar and recomputing.
3. **Multiple entries per family**: score each family with at least two entry types where they make sense (market at
   next open; limit at a retest level with the fill-through rule; stop entry through the trigger level). Count each as
   a version.
4. **Exits**: a stop that can be placed at entry, a target in R or a time exit, and at least one managed variant
   (break-even, partial, trail) where the family suits it. Time exits must be minutes to hours (max 24h for this round's
   LTF rules; the request is "minutes to hours max").
5. **Controls (both)**: (a) random entries in the same coins, same side, same hour-of-day and same regime, same exits;
   (b) the family's own signal shifted by a random 1-7 days (keeps the time-of-day and regime mix). Beat both by the
   margin the pass rule states.
6. **Monte Carlo**: day-clustered bootstrap (5,000 draws) of the trade list: report the 5th/50th/95th percentile of
   mean R, total R, max drawdown at 0.25% and 1% risk, and the chance of a -5R run before +5R. Also a random-order
   shuffle of same-day trades for the demo account.
7. **Demo account**: 100,000 USDT, risk per trade 0.25% (paper route) and 1%, `config/risk.yaml` limits (read it),
   one position per coin, total %, max drawdown, trades a year, at 1x and 2x costs.
8. **Version budget**: at most 40 versions per workstream across all families, counted and listed in the report with
   every number. Finalists: at most 3. "Multiple rounds" means: round 1 screen on design, round 2 refine on design only
   (counts toward the 40), round 3 one validation read per finalist, then the walk-forward years and the Monte Carlo.
9. **Prove your simulator**: reconcile it against the official engine (`src/edgewise/backtest/`) on shared trades
   before trusting it, or use the engine. Round 14/14.5 harnesses (`scripts/research/round14*/`) may be reused; say
   which.
10. **Universe = what the live scan can trade**: Binance + Bybit perps, point-in-time lists (no survivorship), stables,
    leveraged and ratio contracts excluded (`crypto_universe.not_a_coin`).

## Pass rule for the paper route (D-188; yours may be stricter, never looser)
- **Design:** >= 30 trades (or >= 20 independent event days); mean R > 0 with the day-clustered bootstrap 5th
  percentile > 0; profit factor >= 1.2; positive at 2x costs; beats both controls.
- **Validation:** >= 30 trades (or >= 20 event days); mean R > 0; positive at 2x costs; profit factor >= 1.1; positive
  without its best 3 coins and its best 10 days; beats the in-regime random control; positive in at least 3 of the 4
  validation years it traded in (2026 counts if it has 10+ trades).
- A rule that passes goes to paper unpassed at 0.25% risk (`config/risk.yaml → paper_route`; killed at -5R or 30 trades
  below 0R; promotion flagged at 30+ trades >= +0.15R). The full `backtest_gates` are reported beside it and never
  claimed unless met.
- Targets to report truthfully, never force: win rate > 60% with break-even win rate beside it, planned R:R >= 2
  (crypto R:R rule: under 2R is grade D), trades a year, mean net % a trade.

## Already failed (do not retry; a child of a failed family counts as new only if you name the parent, its result and
what is new: new data, new state, new resolution)
Ledger Table A and rounds 11-14 rows, in particular: 15m-4h breakouts and momentum (A07), ICT/SMC on 15m/1h (A08,
A40, A67), range reversion (A09), intraday flush/sweep/capitulation on price only (A06, A13, A15, A26-A28), intraday
micro-effects on price (A14), funding extremes (A33), level-limit plans (A62, A72, D-157), sniper and LTF confirmation
entries (A68, A69), pump fades and whale/OI pump rules (A17, A18, A48-A50), Upbit/Bybit/OKX notice shorts (R11-1,
R12-7), macro releases, CME gap, US close, funding stamps on BTC/ETH 1m (R13-1..R13-4), meta-labeling and learned
rankers (R12-5, R12-6), pairs and residual reversal (A57-A59), weekly baskets (A63).

## Hard limits
Write only in your own folder under `scripts/research/round15/`. Never edit `src/`, `strategies/`, `config/`, `vault/`,
`tests/`, `ui/`, `data/portfolio/` or live logs. No state-changing git. No `make agent`, no bot Play, no servers, no live
scan CLI, no `make api-reload`. Free public data only, no logins, no keys. Do not spawn agents. pandas 3: `load_ohlcv`
index is datetime64[s]; never divide int64 by 10**9, convert with an explicit unit. Tests must not append to live logs.
Keep tool output small (the session swallows output over ~4 KB): print summaries, write tables to files.

## Hand-back (every workstream)
`report.md` in your folder: verdict first; the prereg and deviations; a table of every version (trades, win rate,
break-even win rate, mean R, PF, 1x and 2x costs, design and validation, per year, per regime); controls; Monte Carlo;
demo account; the finalists with the EXACT rule (DSL YAML in `strategies/` style where the DSL can express it, else
the Python function and file, plus what the live scan or bot would need to run it); the paper-route verdict per
finalist; what you could not test and why; data faults and bugs found. Also `changes.md`: the exact edits the lead
should make (YAML, config keys, bot rule), each with its measured effect and whether the evidence is in-sample. Final
message under 400 words: verdict, finalists with their numbers, changes, faults. If you cannot write a file, put its
full text in the final message.
