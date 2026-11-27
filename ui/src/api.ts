// Typed client for the routes in docs/api.md. Every screen reads data through here.
import { useEffect, useRef, useState } from 'react'
import type { LiveEvent } from './desk/live'

export type Market = 'idx' | 'us' | 'crypto' | 'forex' | 'commodity'
export type Side = 'long' | 'short'
export type Verdict = 'forward-test' | 'iterate' | 'reject'

export interface WatchItem { symbol: string; market: Market; ticker: string }
export interface MarketInfo { name: string; tz: string; currency: string; lot_size: number }
export interface Meta {
  name: string
  display_timezone: string
  base_currency: string
  execution: { mode: string; live_enabled: boolean }
  timeframes: string[]
  watchlist: WatchItem[]
  markets: Record<Market, MarketInfo>
  risk: { account: Record<string, number>; position: Record<string, number | boolean> }
  gates: Record<string, number | boolean>
}
export interface Candle { t: number; o: number; h: number; l: number; c: number; v: number }
export interface Candles { symbol: string; tf: string; source: string; candles: Candle[] }
/** GET /api/structure-map: the bars plus the drawings computed from them (research/structure_map.py). `ma` runs bar for bar with `candles`. */
export interface StructureMap extends Candles {
  as_of: string; confirm_bars: number; ma: Record<string, (number | null)[]>
  drawings: (TvShape & { layer: string })[]
  zones: { low: number; high: number; touches: number; side: 'support' | 'resistance' | 'pivot'; flip: boolean }[]
  summary: { trend: 'up' | 'down' | 'mixed' | 'unknown'; detail: string; swings: number
    last_break: { kind: 'BOS' | 'CHoCH'; dir: 'up' | 'down'; price: number; t: number } | null }
}
export interface Quote {
  symbol: string
  last: number | null
  prev_close: number | null
  change: number | null
  change_pct: number | null
  t: number | null
  error: string | null
}
/** GET /api/symbol-details: the Chart panel's name, listing, key statistics, EPS history and profile links. A figure no free source gives is null. */
export interface SymbolDetailsData {
  symbol: string; kind: 'stock' | 'crypto' | 'macro'; ticker: string; name: string | null; exchange: string | null; type_label: string
  sector: string | null; industry: string | null; currency: string | null; logo: string | null; etf?: boolean; base?: string
  stats: Record<string, number | null>
  eps: { period: string; actual: number | null; estimate: number | null }[]
  links: { label: string; url: string }[]
  notes: string[]; sources: string[]
}
export interface TvShape { id: string; tool: string; points: { t: number; price: number; interval?: string; offset?: number }[]; props: Record<string, unknown> }
export interface TvDrawings { symbol: string; pulledAt: string | null; mintick: number | null; shapes: TvShape[] }
export interface Spark { symbol: string; points: number[]; prev_close: number | null; error: string | null }
/** GET /api/strategies/archive: a deleted strategy still in data/cache/strategy-trash/. `blocked`: why a restore is refused now. */
export interface ArchivedStrategy { spec: string; file: string; name: string; deleted_at: number | null; targets: number; blocked: string[] }
export interface Strategy {
  path: string; name: string; market: Market; symbols: string[]; timeframe: string; status: string
  /** The YAML's `kind:` (or swing on daily bars, intraday below): the Tester's label and the Brief pick list it feeds. */
  kind?: 'swing' | 'intraday' | 'bagger'
  /** Plain-English rules (the YAML's `summary:`, or one written from the rules when `summary_auto`). Optional: older servers omit it. */
  summary?: string; summary_auto?: boolean
  /** has a `params:` grid, so the free Tune can search it */
  tunable?: boolean
  /** The vault note that explains the why, if one points at this file */
  note?: string | null
  /** The newest saved backtest of this file */
  latest?: { id: string; symbol: string; tf: string; verdict: Verdict; gates_passed: number; gates_total: number; ran_at: number; grade?: Grade | null } | null
  /** newest finished stocks batch (IDX / NASDAQ tabs) of this file */
  latest_batch?: Pick<BatchListRow, 'job_id' | 'market' | 'universe' | 'mode' | 'filter' | 'verdict_word' | 'gates_passed' | 'gates_total' | 'pooled_trades' | 'pooled_expectancy_r' | 'started'> | null
}
/** POST /api/strategies/improve → GET /api/strategies/improve/{id}: the free parameter search (no AI). */
export interface ImproveJob {
  job_id: string; status: 'running' | 'done' | 'error'; spec: string; symbol: string | null; tf: string | null
  started: number; finished: number | null; error?: string | null
  best: Record<string, unknown> | null; ranked_top: Record<string, unknown>[]; report: string | null; result_id: string | null
}
/** One stock of an IDX multi-stock run. Figures are out-of-sample unless the key says `_is`. */
export interface BatchRow {
  symbol: string; name?: string | null; bars?: number | null; period?: string | null
  trades: number | null; win_rate_pct: number | null; profit_factor: number | null; expectancy_r: number | null
  expectancy_r_is?: number | null; return_pct: number | null; max_drawdown_pct: number | null
  gates_passed: number | null; gates_total: number | null; verdict: Verdict | null; result_id: string | null; error?: string | null
  trades_is?: number | null; time_stop_bars?: number | null
  /** median value traded a day (last 60 days) and the out-of-sample trades' net % per trade */
  value_traded?: number | null; avg_trade_pct?: number | null; avg_win_pct?: number | null; hit_min_pct?: number | null
}
export type BatchMode = 'swing' | 'intraday' | 'bagger'
export interface BatchJob {
  job_id: string; spec: string; name: string; mode: BatchMode; tf: string; status: 'running' | 'done' | 'error'
  done: number; total: number; rows: BatchRow[]; summary: Record<string, unknown> | null; report: string | null
  started: number; finished: number | null; error?: string | null
  /** 'idx' or 'us'; jobs saved before NASDAQ have none and were IDX */
  market?: 'idx' | 'us'; universe?: string; filter?: 'clean' | 'none'
  start?: string; costs?: Backtest['costs']
  /** pooled figures, gates and analysis (jobs finished from 2026-11-25 on) */
  detail?: BatchDetail
  /** the strategy's own targets, measured on the pooled out-of-sample trades */
  targets?: TargetResult[]
}
/** GET /api/backtests/batch: one row of the stocks-batch history (gates and verdict_word are null for jobs from before 2026-11-25). */
export type BatchListRow = Pick<BatchJob, 'job_id' | 'spec' | 'name' | 'market' | 'filter' | 'mode' | 'tf' | 'status' | 'done' | 'total' | 'started' | 'finished' | 'universe'> & {
  verdict?: string | null; verdict_word?: Verdict | null; gates_passed?: number | null; gates_total?: number | null
  pooled_trades?: number | null; pooled_expectancy_r?: number | null
}
/** One target rule (config/targets.yaml) and, on a served result, how the result measured against it. */
export interface TargetRule { metric: string; op: '>=' | '<='; value: number; note?: string }
export interface TargetResult extends TargetRule { label: string; unit: string; actual: number | null; pass: boolean | null }
/** GET /api/strategies/explain: the strategy step by step, and each concept it uses (config/concepts.yaml). */
export type ExplainRole = 'rule' | 'filter' | 'confluence' | 'entry' | 'exit'
export interface ExplainStep { concept: string | null; role: ExplainRole; text: string | null }
export type SketchMark =
  | { type: 'box'; from: number; to: number; lo: number; hi: number; label?: string; tone?: 'accent' }
  | { type: 'level'; from: number; to: number; y: number; label?: string; dash?: boolean; tone?: 'accent' }
  | { type: 'path'; points: [number, number][]; label?: string; tone?: 'accent' }
  | { type: 'label'; at: number; y: number; text: string; tone?: 'accent' }
  | { type: 'band'; from: number; to: number; label?: string; tone?: 'accent' }
export interface ConceptSketch { candles: [number, number, number, number][]; marks?: SketchMark[]; caption: string[] }
/** A real chart window where the concept's own detector fired (scripts/concept_examples.py). */
export interface ConceptExample {
  symbol: string; tf: string; caption: string; at: number
  candles: BriefCandle[]; lines: (number | null)[][]; line_names: string[]; shapes: TvShape[]
}
export interface Concept { name: string; brief: string; note: string | null; sketch: ConceptSketch; example: ConceptExample | null }
export interface StrategyExplain { spec: string; name: string; summary: string | null; written: boolean; steps: ExplainStep[]; concepts: Record<string, Concept> }
export interface TargetsFile { targets: Record<string, TargetRule[]>; metrics: Record<string, { label: string; unit: string }>; ops: string[] }
export interface BucketRow { label: string; trades: number; expectancy_r: number | null; win_rate_pct: number | null; avg_trade_pct: number | null }
export interface BatchDetail {
  stats: { is: Record<string, number | null>; oos: Record<string, number | null>; x2_expectancy_r: number | null }
  gates: Record<string, Gate>; verdict: Verdict; risk_pct: number
  equity: { t: number; v: number }[]
  /** one paper account (Rp 100 jt IDX, $10,000 US) taking the pooled OOS trades under config/risk.yaml; absent on jobs from before 2026-11-25's demo */
  demo?: BatchDemo | null
  breakdown: Record<'year' | 'weekday' | 'reason' | 'hold' | 'price' | 'value', BucketRow[]>
  r_hist: { lo: number; hi: number; trades: number }[]
}
export interface BatchDemo {
  start: number; end: number; currency: string; return_pct: number; max_drawdown_pct: number
  taken: number; skipped: number; halt_pct: number | null; halt_at: number | null; first: number; last: number
  curve: { t: number; v: number }[]
}
export interface BatchTrade {
  symbol: string; entry_time: number; exit_time: number; entry: number; exit: number; pct: number; r: number
  bars: number; reason: string; mfe_r: number | null; mae_r: number | null; value_traded: number | null
  /** confluences matched at entry; missing or null on batches run before it was saved */
  score?: number | null
}
export interface Gate { threshold: number | boolean | null; value: number | null; pass: boolean }
export type Stats = Record<string, number | null | Record<string, number>>
export interface BacktestSummary {
  id: string; name: string; spec: string; symbol: string; tf: string; period: string
  verdict: Verdict; gates_passed: number; gates_total: number; ran_at: number; synthetic: boolean
  /** A to F from the gates and out-of-sample stats; null for synthetic data. Optional: older servers omit it. */
  grade?: Grade | null; score?: number | null; grade_reason?: string | null
}
export type Grade = 'A' | 'B' | 'C' | 'D' | 'F'
/** One saved result inside a strategy grade. expectancy_r, profit_factor and trades are out-of-sample. */
export interface ResultGrade {
  id: string; symbol: string; tf: string; grade: Grade; score: number; thin: boolean
  expectancy_r: number | null; profit_factor: number | null; trades: number | null; verdict: Verdict; reasons: string[]
}
/** GET /api/strategies/grades: real-data results only, best strategy first. */
export interface StrategyGrade {
  spec: string; slug: string; name: string; market: Market | null; grade: Grade; score: number; robust: boolean
  results: ResultGrade[]
}
export interface Trade {
  entry_time: number; exit_time: number; side: Side; entry: number; exit: number
  stop: number | null; target: number | null; qty: number; pnl: number; r: number
  bars: number; reason: string; score: number | null
}
export interface Backtest extends BacktestSummary {
  stats: { all: Stats; is: Stats; oos: Stats; x2: Stats }
  gates: Record<string, Gate>
  cut: number | null
  oos_frac: number
  costs: { buy_fee_pct: number; sell_fee_pct: number; slippage_bps: number; lot_size: number }
  equity: { t: number; v: number }[]
  trades: Trade[]
  report: string
  /** the strategy's own targets, measured on the out-of-sample trades */
  targets?: TargetResult[]
}
export type McModel = 'bootstrap' | 'scenario' | 'block'
export interface McInputs {
  model: McModel
  win_rate?: { dist: string; a: number; b: number; p5: number; p50: number; p95: number }
  trades?: { dist: string; mean: number; p5: number; p95: number }
  cost?: { dist: string; low: number; mode: number; high: number; cost_r: number; applied: boolean }
  outcomes?: string
  block?: number   // block model: trades copied in runs of this many
}
/** Query for the Monte Carlo routes; `seed` left out = the gate's fixed seed. */
export interface McOpts { scope: 'oos' | 'all'; model?: McModel; minScore?: number; seed?: number }
const mcQuery = (o: McOpts) => `scope=${o.scope}&model=${o.model ?? 'bootstrap'}&min_score=${o.minScore ?? 0}` + (o.seed === undefined ? '' : `&seed=${o.seed}`)
/** GET /api/backtests/{id}/monte-carlo. All figures are % change of equity. `runs` is 0 when there are under 2 trades. */
export interface MonteCarlo {
  scope: 'oos' | 'all'; trades: number; runs: number; seed?: number; risk_pct?: number
  risk_from: string | null; synthetic: boolean
  /** which simulation ran, the seed it used, and the strong-trades filter (min_score 0 = every trade kept) */
  model?: McModel; min_score?: number; trades_total?: number; trades_kept?: number
  filter_available?: boolean; filter_note?: string | null
  /** what each uncertain input was (scenario model only; plain `{ model: 'bootstrap' }` otherwise) */
  inputs?: McInputs
  /** Ljung-Box on the R series in trade order (streaks?) and Jarque-Bera on its tails; null under 30 trades */
  independence?: { n: number; independent: boolean; note: string; lb: { q: number; p: number; lags: number }; jb: { skew: number; excess_kurtosis: number; p: number } } | null
  dd?: { p50: number; p95: number; limit: number; pass: boolean }
  final?: { p5: number; p50: number; p95: number }
  p_loss_pct?: number
  real?: { final: number; dd: number; dd_rank_pct: number; path: number[] }
  bands?: { p5: number[]; p25: number[]; p50: number[]; p75: number[]; p95: number[] }
  /** Drawdown limits from config/risk.yaml; hit_pct = share of all runs whose drawdown reached pct. */
  levels?: { label: string; pct: number; hit_pct: number }[]
  paths?: number[][]
  points?: [number, number][]
}
// ── Quant section (GET /api/quant/*). Percentages are plain numbers (2.5 = 2.5%). ──
export interface QuantMeta {
  assets: { key: string; name: string; group: string }[]; groups: string[]; cot: { key: string; label: string; report: string }[]
  vol: { key: string; name: string }[]; horizons: string[]
}
export interface QuantDistribution {
  key: string; name: string; n: number; since: string; asof: string; mean: number; sigma: number; skew: number; kurtosis: number
  beyond2: number; beyond3: number; normal2: number; normal3: number; last: number; last_pct: number
  edges: number[]; counts: number[]; normal: number[]
}
export interface QuantReturns {
  horizons: string[]
  rows: { key: string; name: string; asof: string | null; returns: Record<string, number | null> | null }[]
}
export interface QuantSeasonality {
  key: string; name: string; asof: string; years: [number, number]; current: number; month: number
  by_month: { avg: number | null; pos: number; n: number }[]; best: number; worst: number
  ytd: number | null; seasonal_today: number
  table: { year: number; months: (number | null)[]; total: number | null }[]
  path: { avg: number[]; now: [number, number][] }
  dow: { day: number; avg: number; pos: number; n: number }[]
}
export interface CotStats {
  long: number; short: number; net: number; net_chg: number | null; pct_long: number | null; net_pct_oi: number | null
  index_6m: number | null; index_3y: number | null
}
export interface CotSummary { asof: string; markets: (CotStats & { key: string; label: string; asof: string; weeks: number })[] }
export interface CotReport {
  report: string; name: string; asof: string; open_interest: number
  groups: (CotStats & { key: string; label: string; who: string })[]
}
export interface CotDetail {
  key: string; label: string; weeks: number; reports: CotReport[]
  history: { dates: string[]; series: { key: string; label: string; net: number[] }[] }
}
export interface RateRow {
  key: string; label: string; unit: string; note: string; asof: string; last: number; chg_1m: number | null
  lo: number; hi: number; pos: number | null
}
export interface QuantRates {
  asof: string; curve: { dates: string[]; maturities: string[]; z: number[][] }
  stats: { label: string; last: number; chg_1y_bp: number | null }[]; table: RateRow[]
}
export interface QuantVol {
  key: string; name: string; spot: number; moneyness: number[]
  /** `sigma`: the second strike axis, in standard deviations from the forward (ln(K/F) / (ATM vol x sqrt(T))); each
   *  expiry's `sig` row is on it. `fwd`: the expiry's forward price; `t`: years to expiry. */
  sigma: number[]
  /** `fetched`: when the quotes were read (unix s). `live` false: the venue has no quotes now (Yahoo off-hours), so
   *  this is the saved surface. `source`: "Deribit, live" (BTC, ETH) or "Yahoo, 15 min delayed" (NDX). */
  fetched: number; live: boolean; source: string
  expiries: { date: string; dte: number; iv: (number | null)[]; sig: (number | null)[]; fwd: number; t: number }[]
  atm: { dte: number; iv: number }[]; skew: { dte: number; pct: number; pts: number } | null
}
/** Brief → IHSG story (src/edgewise/brief/story.py). Moves in %, prices in index points, odds as fractions. */
export interface BriefLevel {
  price: number; kinds: string[]; methods: number; pct: number; side: 'support' | 'resistance'
  /** chance of a close at or beyond the level tomorrow, and on any of the next 5 sessions (Monte Carlo) */
  reach_1d?: number; reach_5d?: number
  evidence: { touches: number; held: number; placebo: number; gap: number; gap_low: number; gap_high: number }[]
}
export interface BriefScenario { text: string; targets: BriefLevel[]; causes: string[] }
export interface BriefStory {
  date: string; close: number; change_pct: number; summary: string; caveat: string; level_finding: string
  why: { rows: { key: string; label: string; move: number; unit: string; corr: number; effect_pct: number }[]
    outside_pct: number | null; local_pct: number | null; r2: number | null; sessions: number }
  context: { label: string; value: number; unit: string }[]
  stance: { label: string; reasons: string[] }
  candle: { text: string; patterns: string[]; close_in_range: number | null }
  structure: { dow: string; elliott: string; note: string; leg: { from: number; to: number; up: boolean; retraced: number; text: string } | null
    swings: { price: number; kind: 'high' | 'low'; bars_ago: number }[] }
  levels: { supports: BriefLevel[]; resistances: BriefLevel[] }
  scenarios: { up: BriefScenario; down: BriefScenario }
}
/** GET /api/brief/call (src/edgewise/brief/predict.py). `record` and `monte_carlo` cover forecasts from `test_from` on:
 *  out-of-sample, read once. Rates are fractions. */
export interface CallTier { edge: number; n: number; share: number; hit: number | null }
export interface CallRead {
  call: string; side: 'bullish' | 'bearish'; p_up: number; tier: CallTier | null; edge: boolean; trained_to: string; rows: number
  record: { n: number; from: string; to: string; hit: number; always_up: number; repeat_today: number; brier: number; brier_base: number
    tiers: CallTier[]; big_days: { n: number; hit: number | null; down_share: number | null }
    by_year: { year: number; n: number; hit: number; always_up: number }[] }
  monte_carlo: { n: number; hit: number; interval: [number, number]; edge_over_base: number; edge_interval: [number, number]
    luck_mean: number; luck_95: number; p_value: number; runs: number }
  drivers: { key: string; push: number; value: number | null }[]
}
export interface BriefCall {
  date: string; close: number; night_in: boolean; us_bar: string; test_from: string
  horizons: { key: 'next' | 'after' | 'week'; sessions: number; evening: CallRead; morning: CallRead
    if_night?: { night_pct: number; call: string; side: string; p_up: number }[] }[]
  largest_moves: { date: string | null; move_pct: number; p_up: number; called: boolean }[]
}
/** GET /api/brief/simulation: filtered historical simulation of the IHSG. Bands are index levels per day ahead. */
export interface BriefSimulation {
  date: string; close: number; days: number; paths: number; window: number; from: string; drift_pct_day: number
  vol_next_pct: number; vol_usual_pct: number; bands: Record<'p5' | 'p25' | 'p50' | 'p75' | 'p95', number[]>
  at: { days: number; up: number; p5: number; p50: number; p95: number; down3: number; up3: number }[]
  touch: { down5: number; down10: number; up5: number }; crash_day: number; worst_seen_pct: number; sample: number[][]
  check: { n: number; days: number; since: string; inside90: number; inside50: number; avg_p_up: number; went_up: number; hit: number }
}
/** GET /api/quant/heston: Heston fitted to the option surface. Volatilities in %, `density.z` in % chance per 1% of spot,
 *  `cone` prices in the asset's currency, odds in %. Everything here is risk-neutral (what options price), not a forecast. */
export interface QuantHeston {
  key: string; name: string; spot: number; source: string; fetched: number; live: boolean
  params: { kappa: number; theta: number; sigma: number; rho: number; v0: number }
  vol_now: number; vol_long: number; half_life_days: number; feller: boolean; at_limit: string[]
  fit: { rmse: number; flat_rmse: number; points: number; by_expiry: { dte: number; rmse: number | null }[] }
  density: { days: number[]; moneyness: number[]; z: number[][] }
  cone: { days: number; p5: number; p25: number; p50: number; p75: number; p95: number; atm_iv: number
    down10: number; down10_flat: number; up10: number; up10_flat: number }[]
}
/** GET /api/quant/models: GARCH(1,1) and Merton jump fits on daily closes. Volatilities annualised %, moves in %,
 *  tail counts in days per year. `oos`: forecast error in vol points over the last 30% of the history. */
export interface QuantModels {
  key: string; name: string; implied_name: string | null; n: number; since: string; asof: string; ann: number; sigma_daily: number
  garch: {
    alpha: number; beta: number; persistence: number; half_life_days: number; vol_long: number; vol_next: number
    term: { days: number; vol: number }[]; realised_21: number; implied: number | null
    series: { garch: [number, number][]; realised: [number, number][] }
    oos: { n: number; garch: number; naive: number; implied: number | null }
  }
  jumps: {
    per_year: number; mean: number; sd: number; vol_diffusive: number; share_of_variance: number; aic_gain: number
    tails: { sd: number; move: number; seen: number; jump: number; normal: number }[]; worst: number; worst_date: string
  }
}
/** GET /api/quant/diagnostics: time-series tests on an asset's last 1,500 daily closes (quant/diagnostics.py). */
export interface QuantTestP { stat: number | null; p: number | null }
export interface QuantDiagnostics {
  key: string; name: string; n: number; since: string; asof: string
  regime: 'trending' | 'mean-reverting' | 'random walk'
  adf_price: QuantTestP & { lags: number; crit5: number; unit_root: boolean }
  adf_returns: QuantTestP & { unit_root: boolean }
  lb_returns: { q: number; p: number; lags: number; structure: boolean }
  lb_squared: { q: number; p: number; lags: number; structure: boolean }
  jb: QuantTestP & { skew: number; excess_kurtosis: number; normal: boolean }
  vr: { q: number; vr: number; z: number; p: number }[]
  hurst: number | null
  readings: { test: string; result: string; meaning: string }[]
}
/** GET /api/quant/coint: Johansen on 2-6 symbols (Engle-Granger too for a pair). */
export interface QuantCoint {
  symbols: string[]; assets: string[]; since: string; asof: string; n: number; lags: number; rank: number
  trace: { r: number; stat: number; crit95: number }[]; max_eig: { r: number; stat: number; crit95: number }[]
  rank_by_lags: Record<string, number>; weights: number[]; half_life: number | null; spread_z: number | null
  engle_granger?: { cointegrated: boolean; y_on_x: { p: number; beta: number; half_life: number | null }; x_on_y: { p: number; beta: number; half_life: number | null } }
}
/** GET /api/quant/meanrev: mean reversion of a volatility index. `forecast` bands are the 10th and 90th percentiles. */
export interface QuantMeanRev {
  key: string; since: string; asof: string; n: number; last: number; mean: number; half_life_days: number; z: number; in_21: number
  series: [number, number][]; forecast: Record<'mid' | 'lo' | 'hi', [number, number][]>
  oos: { n: number; ou: number; stay: number }
}
/** GET /api/quant/macro: FRED series as known on each date (publication lag applied), weekly points, 3 years. */
export interface QuantMacro {
  asof: string
  items: { key: string; last: number; lo: number; hi: number; pos: number | null; chg_4w: number; chg_13w: number; series: [number, number][] }[]
}
/** GET /api/quant/vix: VIX family and measured S&P 500 outcomes by VIX handle. Times in `series` are unix seconds. */
export interface VixHandleRow { handle: string; mood: string; days: number; share: number; rv_next: number; ret_median: number; p_down: number; ret_p5: number; vix_change: number }
export interface QuantVix {
  now: Record<string, { value: number; date: string; change: number }>; handle: string; mood: string
  term_ratio: number; term_backwardation_share: number; rv21: number
  implied_move: { spx: number; spx_pct: number; ndx: number; ndx_pct: number }
  series: Record<'VIX' | 'VIX3M' | 'VVIX' | 'RV21' | 'TERM', [number, number][]>
  stats: { since: string; handles: VixHandleRow[]; vrp_mean: number; vix_above_rv: number; corr_future_rv: number; corr_past_rv: number
    inside_1sd: number; inside_2sd: number; same_direction: number; vrp_series: [number, number][] }
  source: string
}
/** GET /api/quant/gex: dealer gamma by strike, dollars per 1% move; calls +, puts - by assumption (see gex.py). */
export interface QuantGex {
  key: string; name: string; fetched: number; live: boolean; source: string; spot: number
  total: number; calls: number; puts: number; zero_gamma: number | null; call_wall: number | null; put_wall: number | null
  top_oi: number[]; expiries: number; contracts: number
  strikes: { k: number; call: number; put: number; oi_call: number; oi_put: number }[]
}
/** GET /api/crypto/liquidations: ESTIMATED liquidation levels (Bybit 5-min OI x assumed leverage mix), USD per 0.1% bin. */
export interface LiqCluster { price: number; usd: number; dist_pct: number; side: 'long' | 'short' }
export interface LiqMap {
  symbol: string; venue: string; price: number; bars: number; days: number; as_of: number
  leverage: Record<string, number>; mm: number
  bins: { price: number; long_usd: number; short_usd: number }[]
  long_clusters: LiqCluster[]; short_clusters: LiqCluster[]; candles: [number, number, number, number, number][]
}
/** GET /api/quant/range: next session's high-low range forecast (HAR) and its out-of-sample record. `pct` is the range as % of the low. */
export interface RangeModelStat { mae: number; gain: number; gain_5y: number; t: number | null; coverage?: number; coverage_5y?: number; width?: number }
export interface QuantRange {
  key: string; name: string; model: string; last_bar: string; for_date: string; close: number
  iv: { symbol: string; value: number } | null
  today: { pct: number; points: number }; median: { pct: number; points: number }
  band80: { low_pct: number; high_pct: number; low_points: number; high_points: number }
  levels: number[]; resid_q: number[]; mu: number
  contracts: { symbol: string; name: string; per_point: number; step: number }[]
  oos: { n_oos: number; first: string; models: Partial<Record<'naive' | 'mean5' | 'mean22' | 'har' | 'iv' | 'har_iv', RangeModelStat>> }
  clustering: { ret: number; ret_r2: number; range: number; range_r2: number; log_range: number; log_range_r2: number; abs_ret: number; abs_ret_r2: number }
  sessions: number; since: string; coef: Record<string, number>; source: string
}
/** GET /api/quant/range/size: position size from the forecast under config/risk.yaml (edgewise.portfolio.risk.range_size). */
export interface RangeSizeRow {
  scenario: 'low' | 'median' | 'high'; label: string; range_points: number; stop_points: number; stop_pct_of_price: number
  range_exceeds_stop: number; qty_by_risk: number; qty_by_cap: number; qty: number; binding: string
  risk_amount: number; risk_pct: number; position_value: number; position_pct: number
}
export interface RangeSize {
  key: string; for_date: string; close: number; equity: number; contract: string | null; per_point: number; step: number
  stop_pct: number; risk_pct_asked: number; risk_pct_used: number; risk_per_trade_pct: number; max_position_pct: number
  risk_amount: number; rows: RangeSizeRow[]; checks: { id: string; label: string; pass: boolean; value: number; limit: number }[]
  ok: boolean; not_checked: string[]
}
/** IDX sectors: shares are fractions (0.2 = 20%); contribution windows are `full`, a year, `last20`, `last60`, each with a `market` total. */
export interface QuantSectors {
  asof: string; weights: Record<string, Record<string, number>>; contribution: Record<string, Record<string, number>>
  variance_share: Record<string, number>; top_stocks: { ticker: string; variance_share: number; weight: number; sector: string }[]
  top_stocks_total: number; breadth: { all: { share: number; stocks: number }; sectors: Record<string, { share: number; stocks: number }> }
  validation: { sessions: number; corr: number; tracking_error_ann_pct: number; mean_diff_ann_pct: number; cum_recon_pct: number; cum_index_pct: number }
  beta_updown: Record<string, { beta: number; best_days_pct: number; worst_days_pct: number }>; sources: string[]; notes: string[]
}
export interface QuantCountries {
  source: string; updated: string | null; countries: { code: string; name: string }[]
  indicators: { key: string; label: string; unit: string }[]
  series: Record<string, Record<string, [number, number][]>>
}
export interface CalendarEvent {
  title: string; currency: string; time: number; impact: 'High' | 'Medium' | 'Low' | 'Holiday'
  forecast: string | null; previous: string | null
}
export interface QuantCalendar { source: string; events: CalendarEvent[]; currencies: string[] }
/** Brain Atlas (GET /api/atlas): the app's knowledge in six regions. `edges` are index pairs into `nodes`. */
export type AtlasKind = 'note' | 'decision' | 'bot' | 'subagent' | 'workflow' | 'tool' | 'strategy' | 'dsl' | 'feed'
export interface AtlasNode { id: string; label: string; region: string; kind: AtlasKind; path: string; sub: string; links: number }
export interface Atlas {
  regions: { key: string; name: string; sub: string; count: number }[]
  nodes: AtlasNode[]; edges: [number, number][]
  /** newest mtime of the source files (unix s) */
  built: number
}
export interface PlanRequest {
  symbol: string; side: Side; entry: number; stop: number; targets: number[]; equity: number
}
export interface PlanCheck { id: string; label: string; pass: boolean; value: number | null; limit: number | null }
export interface Plan {
  market: Market; currency: string; lot_size: number
  risk_per_trade_pct: number; risk_amount: number; stop_distance: number
  qty: number; lots: number; position_value: number; position_pct: number
  fees: { buy_pct: number; sell_pct: number; entry: number; exit_at_stop: number }
  loss_at_stop: number
  targets: { price: number; rr: number | null; profit: number }[]
  checks: PlanCheck[]
  ok: boolean
}
/** One step of a bot's own workflow or of a workflow. `run`: one name, or several when `parallel`; a gate has `run: []`. */
export interface FlowStep { id: string; run: string[]; parallel: boolean; gate: string | null; when: string | null; on_fail: string | null; note: string | null }
export interface Bot { id: string; name: string; role: string; model: string; steps: FlowStep[]; subagents: { name: string; description: string }[] }
export interface Flow { id: string; name: string; description: string; trigger: string; steps: FlowStep[] }
/** GET /api/events: the top bar's "Coming up". `start`/`end` unix s. `live` is the clock inside the window of an event with a stream `url`. */
export interface UpcomingEvent { title: string; start: number; end: number; impact: string; kind: 'fed' | 'president' | 'data'; url: string | null; source: string; live: boolean }
export interface BotRun { ok: boolean; result: string; duration_s: number }

// GET /api/agent-map: the same graph docs/agent-canvas.html draws (docs/api.md). Coordinates are pixels in each canvas's own space.
export type MapNodeKind =
  | 'trigger' | 'agent' | 'router' | 'workflow' | 'bot' | 'sub' | 'gate' | 'merge' | 'output' | 'vault'
  | 'model' | 'tool' | 'memory' | 'parser'
export interface MapNode {
  id: string
  kind: MapNodeKind
  label: string
  x: number
  y: number
  w: number
  h: number
  layer?: string // attachment nodes only
  info: {
    type?: string; description?: string; bot?: string; model?: string; file?: string; prompt?: string
    inputs?: string[] | Record<string, unknown>; outputs?: string[]; subagents?: string[]; tools?: { id: string; desc: string }[]
    step?: string; steps?: string[]; link?: string; condition?: string; on_fail?: string; conditions?: string[]
    impl?: string; status?: string; markets?: string[]; used_by?: string[]; note?: string; icon?: string
  }
}
export interface MapEdge {
  from: string
  to: string
  type: 'main' | 'fail' | 'attach'
  label?: string
  port?: number
  ports?: number
  attach?: string
  layer?: string
}
export interface MapCanvas {
  id: string // "overview", "bot:<id>", "workflow:<id>"
  group: 'Overview' | 'Bots' | 'Workflows'
  title: string
  subtitle: string
  file: string
  nodes: MapNode[]
  edges: MapEdge[]
}
// GET /api/usage: Claude plan usage (bots run on Rassam's subscription, D-008). Missing is null, never 0.
export interface UsageWindow { used_percent: number; resets_at: string | null }
export interface Usage {
  claude: { weekly: UsageWindow | null; five_hour: UsageWindow | null; checked_at: string | null; stale: boolean; detail: string }
}
export interface AgentMap {
  generated_at: string
  root: string
  canvases: MapCanvas[]
  avatars: Record<string, string> // bot id -> data: URL, only when ui/assets/bots/<id>.png exists
}

export interface Mover { symbol: string; ticker: string; change_pct: number; last: number }
export interface Movers { as_of: string; window: string; source: string; stale: boolean; movers: Mover[] }

// GET /api/news/{group}: free headlines (config/news.yaml), cached 60 s per group, no AI. `tags`: watchlist symbols named.
export type NewsGroup = 'us' | 'idx' | 'crypto' | 'macro'
// GET /api/agent-files: a file behind the workflow map, with the hash a save must match
export interface AgentFile { path: string; text: string; hash: string }
/** `labels`: kinds of news the headline matched (Earnings, Hack, Listing…); `important`: any of them is a high-impact kind (rules in config/news.yaml). */
export interface NewsItem { id: string; title: string; url: string; source: string; published: number | null; summary: string; tags: string[]; labels: string[]; important: boolean
  /** search only: false = names neither the ticker nor the company (probably another company) */
  about?: boolean }
/** GET /api/news/breaking: recent high-impact stories across all four groups that passed the verification rules in config/news.yaml
 *  (`basis`: an official source, a trusted newsroom, or several outlets on the same story). `url` is http(s), checked server-side. */
export interface BreakingItem { id: string; title: string; url: string; source: string; published: number; labels: string[]
  basis: 'official' | 'trusted' | 'corroborated'; outlets: string[]; markets: NewsGroup[]; tags: string[] }
export interface BreakingNews { fetched_at: number; hours: number; items: BreakingItem[]; sources: { name: string; count: number; error: string | null; group: NewsGroup }[] }
/** GET /api/news/search?symbol=: headlines about one stock or coin. */
export interface NewsStory { title: string; url: string | null; ids: string[]; count: number; labels: string[]; important: boolean; first: number | null; last: number | null }
/** Code-written read of the headlines (no AI): the same story across outlets is one `story`; `lines` is the short read. */
export interface NewsDigest { total: number; about: number; important: number; labels: Record<string, number>; stories: NewsStory[]; lines: string[] }
export interface NewsSearch { symbol: string; group: NewsGroup; hours: number; items: NewsItem[]; digest?: NewsDigest
  /** which sources answered (Google News, Bing News, IDX announcements); `error` when one failed */
  sources?: { name: string; count: number; error: string | null }[] }
/** POST /api/news/summary: Haiku's short read of the range's headlines (titles only), cached 6 h per symbol and range. */
export interface NewsAiSummary { text: string | null; model: string | null; headlines_used: number; headlines_total?: number; made_at: number; cached: boolean; cost_usd?: number | null }
export interface NewsFeed { group: NewsGroup; name: string; fetched_at: number; refresh_seconds: number; sources: { name: string; count: number; error: string | null }[]; items: NewsItem[] }

export interface SymbolHit { symbol: string; ticker: string; name: string; market: Market }

// GET /api/screener: the Screener screen's table (docs/api.md). Missing is null, never 0.
export type ScreenerGroup = 'idx' | 'us' | 'crypto'
export type Venue = 'binance' | 'bybit'
export interface QuickFilter { id: string; label: string; field: string; op: '>=' | '<=' | '>' | '<'; value: number; abs?: boolean; sort: string }
export type ScreenRow = Record<string, number | string | null> & { symbol: string; last: number; spark: number[] }
export interface ScreenTable {
  group: ScreenerGroup; venue?: Venue; market?: string; source: string; universe: number; as_of: string
  rows: ScreenRow[]; quick_filters: QuickFilter[]; stale: boolean; error: string | null
  missing?: string[]; behind?: string[]; session?: number
  /** stocks: time of the newest 1-minute bar in the table (Yahoo, about 10 min behind for IDX), unix s */
  live_at?: number | null
}

// GET /api/snapshot: the Home quote panel, from free daily bars only (no order book, broker or foreign-flow data).
export interface IdxLimits { ref: number; ara: number; arb: number; tick: number; valid_until: string; stale: boolean }
export interface Level { price: number; label: string; dist_pct: number }
export interface Snapshot {
  symbol: string; market: Market; t: number
  last: number; prev_close: number; change: number; change_pct: number | null
  stats: {
    open: number; high: number; low: number; prev_close: number; volume: number; lots: number | null
    value_est: number; avg_volume_20: number | null; rel_volume: number | null
    atr_14: number | null; atr_pct: number | null; high_52w: number; low_52w: number
  }
  limits: { session: IdxLimits; next: IdxLimits } | null // IDX only
  levels: { above: Level[]; below: Level[] } // highest price first
  history: { t: number; c: number; chg_pct: number | null; v: number; rel_volume: number | null }[] // newest first
}

// GET /api/brief: the IDX end-of-day brief, built by code from free data with no AI (src/edgewise/brief/build.py).
// Everything in it was known at 16:30 Jakarta on `date`. Picks are a ranked watchlist with measured odds: paper only.
export type BriefKind = 'intraday' | 'swing' | 'bagger'
export type BriefTier = 'priority' | 'speculative' | 'wait' | 'defensive'
export interface BriefLevel { price: number; why: string; pct: number } // pct: distance from the close
export interface BriefCandle { t: number; o: number; h: number; l: number; c: number; v?: number } // t: unix s, UTC midnight of the session
// distances are fixed at the close; the real entry is the next open, and stop and target move with it
export interface BriefPlan { kind: BriefKind; ref: number; atr: number; tick: number; stop_dist: number; target_dist: number; entry: number; stop: number; target: number; rr: number; max_days: number
  // take-profit levels, nearest first; the last one sells everything left. Absent on briefs saved before 2026-11-25
  targets?: BriefTarget[]; rr_blended?: number; target_from?: string }
export interface BriefTarget { label: string; price: number; gain_pct: number; r: number; lots: number | null; share: number; full_exit: boolean }
/** The strategy a pick came from, with the out-of-sample evidence behind its grade. */
export interface BriefPickStrategy { spec: string; name: string; tf: string; grade: Grade | null; score: number | null
  tested_on: string | null; oos_trades: number | null; oos_expectancy_r: number | null; oos_profit_factor: number | null }
export interface BriefStrategyRow extends BriefPickStrategy { kind: BriefKind; eligible: boolean; why: string }
export interface BriefPick {
  symbol: string; ticker: string; name: string; kind: BriefKind; plan: BriefPlan; hold: string
  lots: number | null; position_value: number | null; loss_at_stop: number | null
  risk_ok: boolean; risk_checks: { label: string; pass: boolean }[]
  tier: BriefTier; flow_label: string; thesis: string; against: string
  strategy?: BriefPickStrategy; confluence?: number | null; invalidation?: string // absent on briefs saved before 2026-11-25
}
export interface BriefStock {
  symbol: string; ticker: string; name: string; close: number; change_pct: number; rvol: number | null
  ma20: number; ma50: number; atr_pct: number; flow5: number | null; flow20: number | null; flow_score: number | null
  flow_label: string; tags: string[]; average_cost: number | null; cost_gap_pct: number | null
  tier: BriefTier | 'not liquid'; supports: BriefLevel[]; resistances: BriefLevel[]; base_swing: { low: number; high: number } | null
  view: string; strategy: string; flow_note: string
  foreign_net?: number | null; foreign_net_5d?: number // rupiah, a proxy (foreign shares x close); only with the exchange's data
  candles: BriefCandle[]; ma20_line: (number | null)[]; ma50_line: (number | null)[]; tick: number
  drawings: TvShape[] // painted by chart/tvdrawings.ts: levels, fib, trend line, XABCD, position box
}
export interface BriefTradeStats {
  listed?: number; trades?: number; unfilled?: number; win_rate?: number; avg_ret_pct?: number; median_ret_pct?: number
  expectancy_r?: number; profit_factor?: number | null; max_drawdown_pct?: number; median_days?: number
  exits?: Record<string, number>; by_year?: Record<string, { trades: number; win_rate: number; expectancy_r: number }>
  mc_dd95_pct?: number | null
}
export type BriefCost = 'base' | 'fees_only' | 'double'
export interface BriefPeriod {
  from: string | null; to: string | null; sessions: number
  direction?: { up_rate: number; always_up_accuracy: number; follow_us_night: { sessions: number; accuracy: number | null }; median_abs_move_pct: number }
  range?: Record<string, { target: number; sessions: number; low_held: number; high_held: number; both_held: number }> // key: band %, e.g. "80"
  picks: Partial<Record<BriefKind, Partial<Record<BriefCost, BriefTradeStats>>>>
  tiers: Partial<Record<BriefTier, Record<string, { mean_pct: number; down_rate: number; stock_days: number }>>> // inner key: fwd5 | fwd10
}
export interface BriefGate { value: number | null; threshold: number | string; pass: boolean }
export interface BriefScorecard {
  built_at: string; data: { first: string; last: string; source: string; stocks: number }
  rules: { in_sample: [string, string]; out_of_sample_from: string; costs: { buy_pct: number; sell_pct: number; slippage_ticks: number } }
  in_sample: BriefPeriod; out_of_sample: BriefPeriod
  gates: Record<BriefKind, Record<string, BriefGate>>; gates_passed: boolean; gates_passed_by_kind: Record<BriefKind, boolean>
  picks: Record<BriefKind, { all: BriefTradeStats; in_sample: BriefTradeStats }> // `all`: out of sample, config costs
  recent: { date: string; kind: BriefKind; ticker: string; filled: boolean; why: string; ret_pct: number | null; r: number | null }[]
}
export interface BriefVixRow { if: string; sessions: number; up_rate: number | null; avg_move_pct: number | null; avg_abs_pct: number | null }
export interface Brief {
  date: string; built_at: string; decision_time: string
  status: { validated: boolean; paper_only: boolean; note: string }
  index: {
    name: string; close: number; change_pct: number; high: number; low: number; ma20: number; ma50: number; bias: string
    supports: BriefLevel[]; resistances: BriefLevel[]; scenario: string; atr_pct: number | null
    /** IHSG time-series tests (brief/build.py index_behaviour); absent in briefs saved before 2026-11-27 */
    behaviour?: { regime: string; hurst: number | null; returns_autocorr: boolean; lb_p: number; vol_clusters: boolean; excess_kurtosis: number; vol20_pct: number; vol_rank_pct: number | null; vol_state: "high" | "normal" | "low" | null; sessions: number } | null
    range_next: Record<string, number | null> // low50, high50, low80, high80: bounds for the next session
    up_rate_all: number | null; up_rate_sessions: number
    candles: BriefCandle[]; ma20_line: (number | null)[]; ma50_line: (number | null)[]
  }
  morning_check: { if: string; sessions: number; up_rate: number | null; avg_move_pct: number | null }[]
  night_known: { spx_pct: number; bar_date: string } | null // the US session after this brief, once it has closed
  outside: { symbol: string; label: string; close: number; change_pct: number; bar_date: string }[]
  /** VIX known at the decision time, and the composite's next session by VIX handle (sessions before this brief only). */
  vix?: { close: number; change_pct: number; bar_date: string; handle: string; mood: string; spike: boolean
    by_handle: BriefVixRow[]; after_spike: BriefVixRow; all: BriefVixRow; series: [string, number][] } | null
  breadth: { stocks: number; advancers: number; decliners: number; unchanged: number; above_ma20_pct: number; above_ma50_pct: number; value: number; value_vs_20d: number; accumulation: number; distribution: number }
  foreign: { buy: number; sell: number; net: number; net_5d: number; net_20d: number; history: { date: string; net: number }[]; top_buy: { ticker: string; net: number }[]; top_sell: { ticker: string; net: number }[]
    /** Most active brokers, market-wide. `value` is buys plus sells: the exchange's public file does not split the two. */
    brokers?: { rows: { code: string; name: string; type: string | null; value: number; share_pct: number; freq: number }[]
      firms: number; total: number; by_type_pct: Record<string, number> | null; split: boolean } | null } | null
  /** The measured daily view (src/edgewise/brief/outlook.py). Absent on briefs saved before 2026-11-25. */
  outlook?: BriefOutlook | null
  /** The day in words, levels and scenarios (src/edgewise/brief/story.py). Absent on briefs saved before 2026-11-26. */
  story?: BriefStory | null
  picks: Record<BriefKind, BriefPick[]>; risk_map: Record<BriefTier, string[]>; stocks: BriefStock[]
  /** Which strategies may feed the picks (grade `min_grade` or better) and why there are none when there are none. */
  pick_rules?: { min_grade: Grade; note: string; strategies: BriefStrategyRow[]; max: Record<BriefKind, number> }
  scorecard: BriefScorecard | null; headlines: { title: string; url: string; source: string; published: number | null }[]
  // the forward test: picks from briefs written before the next open, scored on the bars that came after
  live?: { briefs: number; picks: number; resolved: number; by_kind: Partial<Record<BriefKind, BriefTradeStats>>
    rows: { date: string; kind: BriefKind; ticker: string; resolved: boolean; filled: boolean; why: string | null; ret_pct: number | null; r: number | null }[] } | null
  notes: string[]; dates?: string[] // saved brief dates, newest first
}

interface OutlookHeld { rate: number; sessions: number }
export interface BriefOutlook {
  date: string; decision_time: string; verdict: string; source: string; not_tested: string[]
  base: { sessions: number; up_rate: number; avg_move_pct: number; avg_abs_pct: number }
  range: { method: string; low50: number; high50: number; low80: number; high80: number; width50_pct: number; width80_pct: number
    held50: OutlookHeld; held80: OutlookHeld; finding: string }
  regime: { line: string; checked: number; conditions: { key: string; if: string; sessions: number; up_rate: number; avg_move_pct: number; avg_abs_pct: number; thin: boolean }[] }
  direction_at_close: { edge: boolean; up_rate: number; sessions: number; finding: string }
  morning: { at: string; reading: string; range_by_night_finding: string
    by_night: { if: string; sessions: number; up_rate: number | null; avg_move_pct: number | null; avg_abs_pct: number | null
      open_sessions: number; open_thin: boolean; avg_gap_pct: number | null; open_to_close_up_rate: number | null }[]
    follow_night_close: { hit_rate: number; sessions: number }; follow_night_open_to_close: { hit_rate: number; sessions: number }
    range_by_night: { if: string; sessions: number; low50: number; high50: number; low80: number; high80: number }[] }
  open_habit: { since: string; sessions: number; gap_up_rate: number; avg_gap_pct: number; open_to_close_up_rate: number; avg_open_to_close_pct: number }
}

// GET /api/stock/analysis: one IDX stock for the Brief's "Stock analysis" tab (src/edgewise/research/stock.py). Free data, no AI.
export interface StockLimits { ara: number; arb: number; ara_pct: number; arb_pct: number; valid_until: string; tick: number; note: string }
export interface StockPeriodRow { period: string; change_pct: number | null; from: string; low: number; low_date: string; high: number; high_date: string }
export interface StockFlowPeriod { from: string; sessions: number; buy: number; sell: number; net: number; flat: boolean; foreign_share_pct: number | null
  total_value: number; price_change_pct: number | null; net_buy_sessions: number; avg_price: number | null }
export interface StockFlowRow { date: string; net: number; buy: number; sell: number; close: number; chg: number | null; chg_pct: number | null; buy_share_pct: number | null; sell_share_pct: number | null }
export interface StockSetupRow { name: string; spec: string; tf: string; kind: BriefKind; grade: Grade | null; eligible: boolean; oos_trades: number | null
  oos_expectancy_r: number | null; tested_on: string | null; why: string; fired: boolean | null; error: string | null }
/** A table the backend lays out itself (company, ownership, financials): the UI draws it as given. */
export interface StockTable { title: string; note?: string; columns: string[]; rows: (string | number | null)[][]
  /** Text columns: left-align every cell (a table of sentences, not of figures). */
  prose?: boolean }
export interface StockSection { headline?: string; tone?: PackTone; as_of?: string; flags?: string[]; about?: string
  tiles?: { label: string; value: string; note?: string }[]; tables?: StockTable[]; notes?: string[] }
export interface StockAction { date: string; title: string; kind: string; note?: string; value?: string }
export interface StockLinkSide { days: number; ihsg_avg_pct: number; stock_avg_pct: number; same_way: number }
export interface StockAnalysis {
  symbol: string; ticker: string; name: string; as_of: string; built_at: string; stale: boolean; errors: string[]; sources: string[]
  /** How the stock moved with the IHSG over the last 250 sessions (absent on analyses saved before 2026-11-26). */
  /** time-series tests on the stock's own closes (research/stock.py statistics); null under 250 sessions */
  statistics?: { from: string; sessions: number; regime: QuantDiagnostics['regime']; hurst: number | null; vr: QuantDiagnostics['vr']
    lb_returns: QuantDiagnostics['lb_returns']; lb_squared: QuantDiagnostics['lb_squared']; jb: QuantDiagnostics['jb']
    readings: QuantDiagnostics['readings']; fits: string; flat_share: number; stale_warning: boolean } | null
  market_link?: { sessions: number; beta: number; corr: number; r2: number; own_noise_pct: number; per_1pct: number; from: string
    ihsg_down: StockLinkSide | null; ihsg_up: StockLinkSide | null } | null
  summary: { bias: string; tone: PackTone; score: number | null; max: number | null; insights: { title: string; text: string; tone: PackTone }[]
    wrong: string[]; do: string; watch: string[]; scenarios: ResearchPack['scenarios'] }
  snapshot: { date: string; close: number; prev: number | null; change: number | null; change_pct: number | null; open: number | null; high: number | null
    low: number | null; volume_shares: number; lots: number; value: number; freq: number | null; avg_price: number | null; non_regular_value: number | null
    listed_shares: number | null; market_cap: number | null; limits_next: StockLimits; limits_today: StockLimits | null; lot_size: number; source: string }
  performance: { rows: StockPeriodRow[]; last: number; history_from: string; from_52w_high_pct: number | null; from_52w_low_pct: number | null; path: [string, number][]; note: string }
  foreign: { periods: Record<string, StockFlowPeriod>; rows: StockFlowRow[]; flat_pct: number; note: string } | null
  setups: { min_grade: Grade; strategies: StockSetupRow[]; plans: BriefPick[]; liquid: boolean; note: string
    brief: { tier: BriefTier; flow_label: string; rvol: number | null; atr_pct: number | null; value20: number | null } | null }
  /** best bid / offer queued at each close, newest first (level 1 only); missing in analyses built before 2026-11-25 */
  queue?: { rows: { date: string; close: number | null; bid: number | null; bid_lots: number; offer: number | null; offer_lots: number
    bid_share_pct: number | null; spread_ticks: number | null }[]; lot_size: number; note: string } | null
  /** daily close-location estimate (value x where the close sits in the day's range), newest first */
  pressure?: { rows: { date: string; clv: number; value: number; net: number }[]; net_5: number; net_20: number; positive: number
    value_20: number; note: string } | null
  /** the session's most active brokers, market-wide (not this stock) */
  brokers?: { date: string; rows: { code: string; name: string; value: number; share_pct: number; freq: number | null }[]; note: string } | null
  pack: ResearchPack | null
  company: StockSection | null; ownership: StockSection | null; financials: StockSection | null
  /** Where the profit came from, claims ahead of the shareholder, a checklist score (absent on analyses saved before 2026-11-26). */
  quality?: StockSection | null
  /** Action by price band, from closed daily bars (absent on analyses saved before 2026-11-26). */
  bands?: (StockTable & { now: string }) | null
  actions: (StockSection & { upcoming: StockAction[]; history: StockAction[]; kinds: string[] }) | null
  unavailable: { panel: string; why: string; needs: string }[]
}

// GET /api/research/pack: the Research Analyst's report numbers, built by code from free data (src/edgewise/research/pack.py)
export type PackTone = 'good' | 'bad' | 'warn' | 'neutral'
export interface PackLevel { key: string; label: string; price: number; low?: number | null; pct: number; kind: 'entry' | 'stop' | 'target' | 'level' }
export interface PackFlowSession { date: string; value: number; net: number; large_net: number; tiers: Record<'large' | 'medium' | 'small', { in: number; out: number }> }
export interface ResearchPack {
  symbol: string; name: string; market: Market; currency: string; as_of: string; built_at: string
  price: { close: number; prev_close: number; change_pct: number; volume: number; avg_volume_20: number; rvol: number | null
    lot_size: number; value: number; ma20: number; ma50: number; vs_ma20_pct: number; vs_ma50_pct: number }
  range: { high: number; low: number; sessions: number; broken: boolean }
  levels: PackLevel[] // highest price first
  cost: { as_of: string; window: number; shares: number; average: number; pct_above: number; profit_ratio: number
    low: number; high: number; rows: { price: number; shares: number }[] } | null
  flow: { method: 'tick' | 'taker'; sessions: PackFlowSession[]; large_min: number; medium_min: number
    large_net_5d: number; positive_sessions: number; coverage_pct?: number | null
    unit?: 'contracts' | null } | null // 'contracts': futures flow is in contracts, not money
  verdict: { bias: string; tone: PackTone; score: number; max: number; decision_level: number; risk_line: number | null
    confirm: string[]; conclusion: string; rule: string
    matrix: { factor: string; evidence: string; reading: string; points: number | null; tone: PackTone }[] }
  scenarios: { name: string; tone: PackTone; trigger: string; route: string; risk: string }[]
  notes: string[]; sources: string[]
  chart: { symbol: string; tf: string; levels: { label: string; price: number; kind: PackLevel['kind'] }[] }
}

export class ApiError extends Error {
  // `errors`: the list some routes add (an agent-file save names each registry error it would cause)
  constructor(message: string, readonly status: number, readonly errors: string[] = []) { super(message) }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response
  try {
    res = await fetch(path, init)
  } catch {
    throw new ApiError('The backend is not answering. Start it with `make api`, or reopen the app.', 0)
  }
  if (!res.ok) {
    const body = await res.json().catch(() => null)
    const d = body?.detail
    const detail = typeof d === 'string' ? d : typeof d?.message === 'string' ? d.message : `Request failed (${res.status}).`
    throw new ApiError(detail, res.status, Array.isArray(d?.errors) ? d.errors.map(String) : [])
  }
  return res.json() as Promise<T>
}

/** POST /api/bots/<id>/stream: the run's events, one JSON line each, passed to `onEvent` as they arrive. Resolves when the stream ends. */
async function streamBotRun(id: string, task: string, onEvent: (e: LiveEvent) => void): Promise<void> {
  let res: Response
  try {
    res = await fetch(`/api/bots/${encodeURIComponent(id)}/stream`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ task }) })
  } catch {
    throw new ApiError('The backend is not answering. Start it with `make api`, or reopen the app.', 0)
  }
  if (!res.ok || !res.body) {
    const body = await res.json().catch(() => null)
    throw new ApiError(typeof body?.detail === 'string' ? body.detail : `Request failed (${res.status}).`, res.status)
  }
  const reader = res.body.getReader(), decoder = new TextDecoder()
  let buf = ''
  for (;;) {
    const { done, value } = await reader.read()
    if (done) break
    buf += decoder.decode(value, { stream: true })
    for (let i = buf.indexOf('\n'); i >= 0; i = buf.indexOf('\n')) {
      const line = buf.slice(0, i).trim()
      buf = buf.slice(i + 1)
      if (!line) continue
      try { onEvent(JSON.parse(line) as LiveEvent) } catch { /* a broken line is skipped, the run goes on */ }
    }
  }
}

const post = <T,>(path: string, body: unknown) =>
  request<T>(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })

export const api = {
  meta: () => request<Meta>('/api/meta'),
  /** `end` (unix s, exclusive) asks for the bars before it: scrolling back past the loaded window. */
  candles: (symbol: string, tf: string, bars = 500, end?: number) =>
    request<Candles>(`/api/candles?symbol=${encodeURIComponent(symbol)}&tf=${tf}&bars=${bars}${end === undefined ? '' : `&end=${end}`}`),
  structureMap: (symbol: string, tf: string, bars = 1000) =>
    request<StructureMap>(`/api/structure-map?symbol=${encodeURIComponent(symbol)}&tf=${tf}&bars=${bars}`),
  quotes: (symbols: string[]) =>
    request<{ quotes: Quote[] }>(`/api/quotes?symbols=${encodeURIComponent(symbols.join(','))}`),
  symbolDetails: (symbol: string) => request<SymbolDetailsData>(`/api/symbol-details?symbol=${encodeURIComponent(symbol)}`),
  /** the panel's news card: the newest few headlines, no AI */
  newsLatest: (symbol: string) => request<NewsSearch>(`/api/news/search?symbol=${encodeURIComponent(symbol)}&hours=72&limit=8`),
  tvDrawings: (symbol: string) => request<TvDrawings>(`/api/tv-drawings?symbol=${encodeURIComponent(symbol)}`),
  sparklines: (symbols: string[]) =>
    request<{ sparks: Spark[] }>(`/api/sparklines?symbols=${encodeURIComponent(symbols.join(','))}`),
  strategies: () => request<{ strategies: Strategy[] }>('/api/strategies'),
  backtests: () => request<{ backtests: BacktestSummary[] }>('/api/backtests'),
  strategyGrades: () => request<{ grades: StrategyGrade[] }>('/api/strategies/grades'),
  backtest: (id: string) => request<Backtest>(`/api/backtests/${encodeURIComponent(id)}`),
  liquidations: (symbol: string) => request<LiqMap>(`/api/crypto/liquidations?symbol=${encodeURIComponent(symbol)}`),
  quant: {
    meta: () => request<QuantMeta>('/api/quant/meta'),
    distribution: (asset: string) => request<QuantDistribution>(`/api/quant/distribution?asset=${encodeURIComponent(asset)}`),
    returns: () => request<QuantReturns>('/api/quant/returns'),
    seasonality: (asset: string, years: number) =>
      request<QuantSeasonality>(`/api/quant/seasonality?asset=${encodeURIComponent(asset)}&years=${years}`),
    cot: () => request<CotSummary>('/api/quant/cot'),
    cotDetail: (key: string) => request<CotDetail>(`/api/quant/cot/${encodeURIComponent(key)}`),
    rates: () => request<QuantRates>('/api/quant/rates'),
    vol: (asset: string) => request<QuantVol>(`/api/quant/vol?asset=${encodeURIComponent(asset)}`),
    vix: () => request<QuantVix>('/api/quant/vix'),
    range: (asset: string) => request<QuantRange>(`/api/quant/range?asset=${encodeURIComponent(asset)}`),
    rangeSize: (p: { asset: string; equity: number; stop_pct: number; contract?: string; risk_pct?: number }) => {
      const qs = new URLSearchParams({ asset: p.asset, equity: String(p.equity), stop_pct: String(p.stop_pct) })
      if (p.contract) qs.set('contract', p.contract)
      if (p.risk_pct !== undefined) qs.set('risk_pct', String(p.risk_pct))
      return request<RangeSize>(`/api/quant/range/size?${qs}`)
    },
    heston: (asset: string) => request<QuantHeston>(`/api/quant/heston?asset=${encodeURIComponent(asset)}`),
    models: (asset: string) => request<QuantModels>(`/api/quant/models?asset=${encodeURIComponent(asset)}`),
    meanrev: (index: string) => request<QuantMeanRev>(`/api/quant/meanrev?index=${encodeURIComponent(index)}`),
    diagnostics: (asset: string) => request<QuantDiagnostics>(`/api/quant/diagnostics?asset=${encodeURIComponent(asset)}`),
    coint: (symbols: string, years: number) => request<QuantCoint>(`/api/quant/coint?symbols=${encodeURIComponent(symbols)}&years=${years}`),
    macro: () => request<QuantMacro>('/api/quant/macro'),
    gex: (asset: string) => request<QuantGex>(`/api/quant/gex?asset=${encodeURIComponent(asset)}`),
    countries: () => request<QuantCountries>('/api/quant/countries'),
    sectors: () => request<QuantSectors>('/api/quant/sectors'),
    calendar: () => request<QuantCalendar>('/api/quant/calendar'),
  },
  atlas: () => request<Atlas>('/api/atlas'),
  monteCarlo: (id: string, o: McOpts) =>
    request<MonteCarlo>(`/api/backtests/${encodeURIComponent(id)}/monte-carlo?${mcQuery(o)}`),
  runBacktest: (body: { spec: string; symbol?: string | null; tf?: string | null; start?: string | null; oos?: number }) =>
    post<Backtest>('/api/backtests', body),
  improveStrategy: (body: { spec: string; symbol?: string | null; tf?: string | null; start?: string | null }) =>
    post<{ job_id: string }>('/api/strategies/improve', body),
  improveJob: (id: string) => request<ImproveJob>(`/api/strategies/improve/${encodeURIComponent(id)}`),
  runBatch: (body: { spec: string; mode: BatchMode; universe?: string; symbols?: string[]; start?: string | null; oos?: number; filter?: 'clean' | 'none' }) =>
    post<{ job_id: string }>('/api/backtests/batch', body),
  targets: () => request<TargetsFile>('/api/strategies/targets'),
  strategyExplain: (spec: string) => request<StrategyExplain>(`/api/strategies/explain?spec=${encodeURIComponent(spec)}`),
  /** The strategy file's YAML, and a checked save (400 lists every reason as ApiError.errors; the old text is backed up). */
  strategySource: (spec: string) => request<{ spec: string; text: string }>(`/api/strategies/source?spec=${encodeURIComponent(spec)}`),
  saveStrategySource: (spec: string, text: string) => request<{ spec: string; name: string; backup: string }>('/api/strategies/source', {
    method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ spec, text }),
  }),
  /** Moves the strategy file to data/cache/strategy-trash/ (restorable); nothing is erased. */
  strategyArchive: () => request<{ archive: ArchivedStrategy[] }>('/api/strategies/archive'),
  restoreStrategy: (file: string) => request<{ spec: string; name: string }>('/api/strategies/restore', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ file }),
  }),
  deleteStrategy: (spec: string) => request<{ spec: string; trash: string }>(`/api/strategies?spec=${encodeURIComponent(spec)}`, { method: 'DELETE' }),
  saveTargets: (spec: string, targets: TargetRule[]) =>
    request<{ spec: string; targets: TargetRule[] }>('/api/strategies/targets', {
      method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ spec, targets }),
    }),
  batchJob: (id: string) => request<BatchJob>(`/api/backtests/batch/${encodeURIComponent(id)}`),
  batchTrades: (id: string) => request<{ trades: BatchTrade[]; is_r: number[] }>(`/api/backtests/batch/${encodeURIComponent(id)}/trades`),
  batchMonteCarlo: (id: string, o: McOpts) =>
    request<MonteCarlo>(`/api/backtests/batch/${encodeURIComponent(id)}/monte-carlo?${mcQuery(o)}`),
  batchJobs: () => request<{ jobs: BatchListRow[] }>('/api/backtests/batch'),
  plan: (body: PlanRequest) => post<Plan>('/api/plan', body),
  bots: () => request<{ bots: Bot[] }>('/api/bots'),
  workflows: () => request<{ workflows: Flow[] }>('/api/workflows'),
  events: () => request<{ now: number; events: UpcomingEvent[]; error: string | null }>('/api/events'),
  runBotStream: streamBotRun,
  /** Ends a live run; its stream then closes with an error event (status 499). */
  stopBotRun: (runId: string) => post<{ ok: boolean }>(`/api/bots/runs/${encodeURIComponent(runId)}/stop`, {}),
  runBot: (id: string, task: string) => post<BotRun>(`/api/bots/${encodeURIComponent(id)}/run`, { task }),
  usage: () => request<Usage>('/api/usage'),
  agentMap: () => request<AgentMap>('/api/agent-map'), // ~210 KB, rebuilt per call: fetch once per Desk visit
  movers: (limit = 20) => request<Movers>(`/api/movers?limit=${limit}`),
  news: (group: NewsGroup, limit = 80) => request<NewsFeed>(`/api/news/${group}?limit=${limit}`),
  breaking: () => request<BreakingNews>('/api/news/breaking'),
  newsSummary: (symbol: string, hours: number, refresh = false) => post<NewsAiSummary>('/api/news/summary', { symbol, hours, refresh }),
  newsSearch: (symbol: string, hours = 72) => request<NewsSearch>(`/api/news/search?symbol=${encodeURIComponent(symbol)}&hours=${hours}&limit=5000`),
  agentFile: (path: string) => request<AgentFile>(`/api/agent-files?path=${encodeURIComponent(path)}`),
  saveAgentFile: (path: string, text: string, base_hash: string) =>
    request<{ path: string; hash: string; warnings: string[] }>('/api/agent-files', {
      method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ path, text, base_hash }),
    }),
  /** Type-ahead over free lists: Binance USDT pairs, LQ45, S&P 500. */
  symbols: (q: string, limit = 12) =>
    request<{ results: SymbolHit[] }>(`/api/symbols?q=${encodeURIComponent(q)}&limit=${limit}`),
  screener: (group: ScreenerGroup, venue: Venue) => request<ScreenTable>(`/api/screener?group=${group}&venue=${venue}`),
  snapshot: (symbol: string) => request<Snapshot>(`/api/snapshot?symbol=${encodeURIComponent(symbol)}`),
  briefCall: () => request<BriefCall>('/api/brief/call'),
  briefSimulation: (days = 21) => request<BriefSimulation>(`/api/brief/simulation?days=${days}`),
  brief: (date?: string, refresh = false) =>
    request<Brief>(`/api/brief?${date ? `date=${date}&` : ''}${refresh ? 'refresh=1' : ''}`),
  stockAnalysis: (symbol: string, refresh = false) =>
    request<StockAnalysis>(`/api/stock/analysis?symbol=${encodeURIComponent(symbol)}${refresh ? '&refresh=1' : ''}`),
  stockList: () => request<{ stocks: { ticker: string; name: string }[] }>('/api/stock/list'),
  researchPack: (symbol: string, refresh = false) =>
    request<ResearchPack>(`/api/research/pack?symbol=${encodeURIComponent(symbol)}${refresh ? '&refresh=1' : ''}`),
}

// ── useQuery: a small stale-while-revalidate cache ───────────────────────────
// Switching back to a symbol shows the cached data at once, then refreshes it.
const cache = new Map<string, unknown>()
const inflight = new Map<string, Promise<unknown>>()

/** Fetch once and share the promise, so a prefetch and a render never double up. */
export function fetchCached<T>(key: string, fn: () => Promise<T>): Promise<T> {
  const running = inflight.get(key)
  if (running) return running as Promise<T>
  const p = fn()
    .then((v) => { cache.set(key, v); return v })
    .finally(() => inflight.delete(key))
  inflight.set(key, p)
  return p
}

export function invalidate(prefix: string) {
  for (const k of cache.keys()) if (k.startsWith(prefix)) cache.delete(k)
}

export interface Query<T> { data: T | undefined; error: ApiError | undefined; loading: boolean; refresh: () => void }

/** `key === null` skips the request. `refreshMs` re-fetches while the window is visible. */
export function useQuery<T>(key: string | null, fn: () => Promise<T>, refreshMs?: number): Query<T> {
  const [, bump] = useState(0)
  const state = useRef<{ key: string | null; error?: ApiError; loading: boolean }>({ key: null, loading: false })
  const fnRef = useRef(fn)
  fnRef.current = fn

  if (state.current.key !== key) state.current = { key, loading: key !== null }

  const load = useRef((k: string) => {
    state.current.loading = true
    fetchCached(k, () => fnRef.current())
      .then(() => { if (state.current.key === k) state.current.error = undefined })
      .catch((e) => {
        if (state.current.key === k) state.current.error = e instanceof ApiError ? e : new ApiError(String(e), 0)
      })
      .finally(() => {
        if (state.current.key === k) { state.current.loading = false; bump((n) => n + 1) }
      })
  }).current

  useEffect(() => {
    if (key === null) return
    load(key)
    if (!refreshMs) return
    const id = setInterval(() => { if (!document.hidden) load(key) }, refreshMs)
    return () => clearInterval(id)
  }, [key, refreshMs, load])

  return {
    data: key === null ? undefined : (cache.get(key) as T | undefined),
    error: state.current.error,
    loading: state.current.loading,
    refresh: () => { if (key !== null) load(key) },
  }
}
