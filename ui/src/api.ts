// Typed client for the routes in docs/api.md. Every screen reads data through here.
import { useEffect, useRef, useState, useSyncExternalStore } from 'react'
import type { LiveEvent } from './desk/live'
import { keep, recall } from './lib/keep'
import type { PlanDraft } from './lib/store'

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
  /** when the server read the price, unix seconds; it keeps one for up to a minute */
  fetched?: number
  error: string | null
}
/** GET /api/symbol-details: the Chart panel's name, listing, key statistics, EPS history and profile links. A figure no free source gives is null. */
/** A small US company on the dated do-not-hold list (src/lemma/data/do_not_hold.py). `fell` of 100 companies with this many reasons
 *  fell in the next half year, the middle one by `middle_pct`; without that count, `worse` of 100 trailed the small-company fund. */
export interface DoNotHold { as_of: string; known: string; reasons: string[]; fell: number | null; middle_pct: number | null; worse: number | null }
/** A Jakarta stock whose latest quarter is a loss or dear (src/lemma/data/weak_quarter.py). `known`: the day the report went up; `yield_pct`:
 *  quarter profit times four, in percent of the market value that day; `as_of`: the last session it was worked out on. */
export interface WeakQuarter { as_of: string; known: string; report: string; yield_pct: number }
/** Prices it closed above about 99 times in 100 (src/lemma/brief/floors.py). `broke`: spans whose promise failed in the test, so no floor
 *  is given; `why`: why there is none at all. `when_wrong` is the average result, in percent, of the times it closed lower. */
export interface PriceFloor {
  rows: { label: string; until: string; low: number; pct: number; held: number; when_wrong: number; tries: number; worst_year: number; worst_held: number }[]
  broke: { label: string; held: number }[]; tested_on: string | null; made: string; why: string | null
}
export interface SymbolDetailsData {
  avoid?: DoNotHold | WeakQuarter | null; floor?: PriceFloor | null // floor: US stocks only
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
/** GET /api/paper-books: a paper strategy that is code, not a file (src/lemma/forwardtest/books.py). `tested` and `years`
 * are the reviewer's figures after costs; the rest is its own paper account. */
export interface CodedStrategy {
  rule: string; name: string; market: 'idx' | 'us' | 'crypto' | 'tw' | 'mixed'; currency: string; round: number; review: string; what: string; warning: string
  grade: Grade; checks: { label: string; value: string; ok: boolean; critical: boolean }[]
  tested: { year_pct: number; sharpe: number; max_drawdown_pct: number; window: string; note?: string }
  years: { year: number; ret_pct: number }[]
  /** `waits`: its data is not in yet, so not an error; `missed`: too late to decide for the last session. No figures when its file cannot be read. */
  state: string; error: string | null; waits: string | null; next_try: number | null; missed: boolean
  since: number | null; equity: number | null; return_pct: number | null; max_drawdown_pct: number | null
  halt_pct: number | null; closed: number | null; n_positions: number; n_orders: number
  positions: { symbol: string | null; side: Side; weight: number | null }[]
  green: GreenDays
  plan: PlanCheck | null // null: no rules written for it
  split: { on_exchanges: number; in_bills: number; bill_rate_pct: number; top_up: number; interest: number } | null // Coin Desk only
}
/** Where an account stands against its pass and drop rules (src/lemma/forwardtest/paper_rules.py). It only reports. `result_pct` is the account's
 *  result less `beta` x its market, and less Treasury bills when `less_bills`; `enough`: [so far, needed]. */
export interface PlanCheck {
  state: 'early' | 'waiting' | 'on_plan' | 'below' | 'ended'; why: 'fall' | 'check' | null; result_pct: number | null; line_pct: number | null
  enough: { days: [number, number]; trades?: [number, number]; weekends?: [number, number] }
  checks: { day: string; ends_pct: number; keeps_pct: number; result_pct: number | null; verdict: 'ended' | 'kept' | 'open' | 'early' | null }[]
  planned_pct: number; fall_pct: number; market: 'SPY' | '^JKSE' | '^TWII' | 'BTC-USD' | null; beta: number | null; less_bills: boolean
  note: string | null; luck_passes_pct: number; years_alone: number
}
/** [green, all] days, weeks and months on which the account moved, and the share to plan on in percent. `early`: under `need` days. */
export interface GreenDays {
  days: [number, number]; weeks: [number, number]; months: [number, number]; early: boolean; need: number
  plan: { a_year: number; days: number; weeks: number; months: number } | null
}
/** GET /api/commodity-picks: a dated list (config/round22/commodity_picks.json). `votes` follow `facts`: 1 for, -1 against, 0 no say. */
export interface CommodityPicks {
  as_of: string; until: string; expired: boolean; facts: string[]
  odds: { right: number; days: number; avg_pct: number; win_pct: number; loss_pct: number; right_since_2010: number }
  funds: { a_year_pct: number; worst_fall_pct: number }
  rows: { name: string; read: 'buy' | 'avoid' | 'none'; for: number; against: number; votes: number[]; month_pct: number; quarter_pct: number }[]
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
  market?: 'idx' | 'us' | 'crypto'; universe?: string; filter?: 'clean' | 'none'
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
  orders?: number; return_p5?: number; return_p95?: number  // median of seeded same-time orders (jobs from 2026-12-13)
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
  costs: { buy_fee_pct: number; sell_fee_pct: number; slippage_bps: number; lot_size: number; slippage_ticks?: number }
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
/** Each economy's main stock index (World map, Markets layer); `country` is the map's ISO alpha-3 code. */
export interface QuantWorldMarkets {
  horizons: string[]
  rows: (QuantReturns['rows'][number] & { country: string })[]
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
/** Brief → IHSG story (src/lemma/brief/story.py). Moves in %, prices in index points, odds as fractions. */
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
/** GET /api/brief/call (src/lemma/brief/predict.py). `record` and `monte_carlo` cover forecasts from `test_from` on:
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
  /** next session only (round 12): the live record against shadow challengers; `model` makes the call */
  tournament?: Tournament; model?: string
}
export interface BriefCall {
  /** `asia_open_in`: the 08:45 next-session row includes the opening gaps of Tokyo, Seoul and Taipei (false before they print). */
  date: string; close: number; night_in: boolean; asia_open_in?: boolean; us_bar: string; test_from: string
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
/** GET /api/quant/risk: VaR/ES, drawdown, beta, volatility estimators and the random walk for one asset (quant/risk.py).
 *  Points are [unix seconds, value] except `beta.points` ([benchmark %, asset %] weekly) and `cone.path` ([session, %]). */
type Pts = [number, number][]
export interface RiskFit { beta: number; alpha: number; corr: number; r2: number; n: number }
export interface QuantRisk {
  key: string; name: string; bench: { key: string; name: string }; since: string; asof: string; n: number
  moves: Pts; worst_day: { date: string; pct: number }; best_day: { date: string; pct: number }
  var: {
    mean: number; sigma: number
    levels: { level: number; var_hist: number; var_normal: number; es_hist: number; es_normal: number }[]
    breaches: { days: number; hits: number; expected: number; kupiec_p: number; by_year: { year: number; hits: number; days: number }[]; series: Pts; hit_dates: string[] }
  }
  drawdown: {
    max_dd: number; peak: string; trough: string; recovered: string | null; longest_underwater_days: number
    now: number; now_sessions: number; by_years: { years: number | null; max_dd: number }[]; series: Pts
  }
  beta?: { recent: RiskFit; full: RiskFit; since: string; crash: { worst: RiskFit; rest: RiskFit; cut: number }; points: Pts; rolling: Pts; rolling_range: [number, number] }
  estimators: {
    ann: number; lambda: number; ewma_memory_days: number
    garch: { alpha: number; beta: number; persistence: number; half_life_days: number; long_run: number }
    now: Record<'hv' | 'ewma' | 'garch', number>; biggest_daily_fall: Record<'hv' | 'ewma' | 'garch', number>
    series: Record<'hv' | 'ewma' | 'garch', Pts>
  }
  random_walk: {
    sigma_daily: number; since: string; rows: { n: number; measured: number; sqrt_rule: number; vr: number }[]
    cone: { start: string; sigma_then: number; path: Pts; outside_2sd: number; end: number; end_band: number }
  }
}
/** GET /api/quant/macro: FRED series as known on each date (publication lag applied), weekly points, 3 years. */
export interface QuantPair {
  key: string; label: string; legs: [string, string]; asof: string
  beta: number; fit: { from: string; to: string }; p_fit: number; p_after: number | null
  band: { mean: number; sd: number }; outside_fit: number; outside_after: number | null
  spread: Pts; p_roll: Pts; roll_sessions: number; share_coint: number; now: { spread: number; z: number }
}
export interface QuantCredit {
  since: string; asof: string; n: number; lags: { k: number; corr: number }[]; band: number
  now: number; median: number; pct_now: number; peak: { date: string; value: number }; spread: Pts
}
export interface SentimentRow {
  key: string; name: string; group: string; stands_in_for: string; value: number | null; unit: string
  pct_now: number | null; pct_1m: number | null; pct_3m: number | null; since: string; asof: string
  source: string; risk_on_when: string; in_average: boolean; note: string
}
export interface VolShock {
  name: string; asof: string | null; rv: number | null; mean: number | null; sd: number | null; line: number | null
  above: boolean; z: number | null; episodes: string[]; series: [number, number, number, number][]
}
export interface QuantSentiment {
  asof: string; start: string; rows: SentimentRow[]; dropped: { key: string; name: string; reason: string }[]
  shock: Record<'ES' | 'IHSG', VolShock>
}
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
/** GET /api/quant/range/size: position size from the forecast under config/risk.yaml (lemma.portfolio.risk.range_size). */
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
  /** false when the World Bank did not answer and this is the copy saved from the last good read */
  live?: boolean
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
/** GET /api/top-alerts: the few moments that pop up with a ding. `start` unix s for a release, null for an insider move. */
export interface BigMoment { id: string; kind: 'event' | 'insider'; title: string; note: string; start: number | null }
export interface BotRun { ok: boolean; result: string; duration_s: number }
/** GET /api/bots/runs: a question sent to a bot, kept in logs/runs/ (core/run_log.py). `cut`: the app closed before the answer. `started` in seconds. */
export interface SavedRun {
  id: string; run_id: string | null; bot: string; bot_name: string; question: string; started: number
  status: 'running' | 'done' | 'error' | 'stopped' | 'cut'; duration_s: number
}
/** GET /api/bots/runs/{id}: the same with its answer, and the whole question. */
export type SavedAnswer = Omit<SavedRun, 'bot_name'> & { result: string | null; error: string | null }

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
/** What a crypto table, scan or movers list covers: both exchanges together, or one (older saved scans). */
export type VenueScope = 'all' | Venue

// POST /api/screener/scan + GET /api/screener/scan[/{id}]: the Screener popup's Run (src/lemma/screener/scan.py)
export type ScanKind = 'intraday' | 'swing'
export type ScanRisk = 'low' | 'medium' | 'high' | 'very high'
/** A limit-entry plan (src/lemma/screener/limits.py). Untested: no backtest covers limit entries. */
export interface LimitPlan {
  entry: number; stop: number; targets: number[]; level: string; zone: [number, number]; rr: number
  /** unix seconds: an unfilled order ends then, or when the price reaches the target first */
  expires: number
  /** the position as % of the balance at the normal risk, before the position cap; fees both ways in R */
  size_pct: number; cost_r: number
  thesis: string; invalidation: string; against: string
  tps?: { r: number; pct: number; price: number }[]
}
export interface CoinLimit extends LimitPlan { grade: Grade; score: number; risk: ScanRisk; why: string[]; met: number; total: number }
/** One coin's long and short limit plans: null where no usable level is in reach. No strategy backs them. */
export interface ScanCoin {
  symbol: string; name: string; venues?: Venue[] | null; tf: string; price: number; bar_time: number
  long: CoinLimit | null; short: CoinLimit | null
  coin_rank?: { long: CoinRank; short: CoinRank } | null
}
/** How a strategy did on coins of this size (volume rank on Binance perps), from its file's coin_ranks. */
export interface SizeTest {
  result: 'supported' | 'failed' | 'unknown' | 'unavailable'; rank: number | null; first?: number; to?: number | null
  trades?: number; win_pct?: number; breakeven_pct?: number; avg_r?: number; avg_r_without_best_3?: number; period?: string
}
/** A stock's place in the day's ranking (src/lemma/screener/idx_order.py); without a grade it was not ranked and `why` says why. */
export interface StockRank { grade: Grade | null; day: string; why: string[]; place?: number; of?: number; votes?: number; up20_pct?: number; mean20_pct?: number; win20_pct?: number; loss20_pct?: number; worst_year_pct?: number; best_year_pct?: number }
/** A coin's place on one side (src/lemma/screener/coin_rank.py). `wins`, `beats`: of 100, over the next 7 days. */
export interface CoinRank { grade: Grade; place: number; of: number; wins: number; beats: number; why: string[]; against: string[] }
export interface PickOrder { day: string | null; of: number; error: string | null; note: string }
export interface ScanRow {
  avoid?: WeakQuarter | null // IDX: the warning as it stands now
  stock_rank?: StockRank | null; coin_rank?: CoinRank | null // IDX swing and crypto scans from 2026-12-25
  size_test?: SizeTest | null
  symbol: string; name: string; side: 'long' | 'short'; strategy: string; spec: string; strategy_grade: Grade | null
  venues?: Venue[] | null; watch_only?: boolean
  tf: string; fired: boolean; share: number; met: number; total: number; missing: string[]
  plan: { limit?: LimitPlan | null; entry: number; stop: number; targets: number[]; tps?: { r: number; pct: number; price: number }[]; manage?: string | null; target_note: string | null; atr_pct: number | null; value_traded: number | null
    /** the strategy enters on a buy stop at `entry`, live this many sessions after the bar at `bar_time` (D-165) */
    entry_stop?: { within_bars: number; bar_time: number } | null }
  hold: string | null; flags: Record<string, boolean>; pump: string | null; bar_time: number
  /** how often and how fast the strategy's own backtest trades reached this target's R (backtest/timing.py) */
  eta: { level_r: number; hit_pct: number; median_days: number | null; p25_days: number | null; p75_days: number | null; n: number; unit: 'days' | 'sessions' } | null
  grade: Grade; score: number; risk: ScanRisk; rr: number | null; why: string[]
}
export interface ScanResult {
  market: ScreenerGroup; kind: ScanKind; venue: VenueScope | null; as_of: string; min_share: number
  watch_only?: boolean // no live strategy: retired ones were used, so nothing here has a tested edge
  watch_why?: string | null
  strategies: { spec: string; name: string; tf: string; grade: Grade | null; watch?: boolean }[]
  rows: ScanRow[]; matches?: number; scanned: number; universe: number; what: string; errors: string[]; note: string
  coins?: ScanCoin[] | null; coins_note?: string | null // crypto scans since D-123
  stock_order?: PickOrder; coin_order?: PickOrder // what the list is sorted by
}
// The paper broker (src/lemma/forwardtest/broker.py): paper only, nothing reaches an exchange. Times are unix seconds.
export type PaperOrderType = 'market' | 'limit' | 'stop'
/** Where a paper trade came from (src/lemma/forwardtest/setups.py): `possible` is never counted as evidence. */
export interface PaperSetup { how: 'recorded' | 'matched' | 'possible'; strategy: string; spec: string; tf: string; grade: Grade | null; watch_only: boolean | null }
export interface PaperOrder {
  id: string; symbol: string; market: string; side: Side; type: PaperOrderType; price: number | null; ref: number
  stop: number; target: number | null; qty: number; lots: number | null; currency: string | null; created: number
  leverage?: number // D-108: crypto, forex and commodity orders; missing on orders placed before it (1×)
  expires?: number // Screener limit orders only: when it ends unfilled
  setup?: PaperSetup | null
}
export interface PaperPosition {
  id: string; symbol: string; market: string; side: Side; type: PaperOrderType; qty: number; lots: number | null
  /** target null: its strategy has none, so its own exits or the stop close it */
  entry: number; entry_fee: number; opened: number; stop: number; target: number | null; risk: number; currency: string | null
  /** D-128: set when the trade follows its strategy's own exits; missing or null on every other trade */
  exits?: { tf: string } | null
  parts?: { t: number; price: number; qty: number }[]; qty0?: number; booked?: { pnl: number }
  /** the stop and target at the fill, before any was moved; missing on the oldest rows */
  init?: { stop: number; target: number | null }
  /** set once Close is pressed: the exit fills at the next bar's open */
  closing: number | null; last: number | null; upnl: number | null; r: number | null
  /** Rassam's own trade (chart/paperbook.ts joinBooks): closes and reverses at once */
  hand?: boolean
  /** D-108: leverage, the margin it ties up and the liquidation price (null at 1×); missing on older positions */
  leverage?: number; margin?: number; liquidation?: number | null
  setup?: PaperSetup | null
}
export type PaperReason = 'stop' | 'target' | 'manual' | 'exit_rule' | 'early_profit' | 'time_stop' | 'soft_time_stop' | 'early'
export interface PaperTrade extends Omit<PaperPosition, 'closing' | 'last' | 'upnl'> {
  exit: number; exit_fee: number; funding: number; closed: number; reason: PaperReason; pnl: number
  /** reason 'early': the early-exit rule and its numbers (forwardtest/early.py) */
  detail?: string | null
}
export interface PaperAccount {
  start: number; realized: number; peak: number; equity: number; open_pnl: number; trades: number; wins: number; currency: string | null
}
export interface PaperBook {
  as_of: number; accounts: Record<string, PaperAccount>; positions: PaperPosition[]; orders: PaperOrder[]
  trades: PaperTrade[]; errors: Record<string, string>
}
export interface PaperOrderIn {
  symbol: string; side: Side; type: PaperOrderType; price: number | null; stop: number; target: number
  leverage?: number | null // crypto, forex, commodities; null = the highest whose liquidation sits past the stop
  at?: number | null // market orders: the price on screen, filled at once; null = the server's last price
}
export interface PaperCheck { id: string; label: string; pass: boolean; value: unknown; limit: unknown }
/** `position`: a market order of Rassam's own, already filled. `order`: one that waits. */
export interface PaperPlaced { ok: boolean; order?: PaperOrder | null; position?: PaperPosition | null; checks: PaperCheck[] }
/** POST /api/paper/setups: the Screener's Paper buttons. Every price comes from the saved scan on the server. */
export interface SetupKey { symbol: string; spec: string; side: Side; order?: 'market' | 'limit' }
/** `type`: the order it became. `stop`: the strategy enters on a buy stop, waiting at `price` (D-165). */
export interface PaperSetupResult extends SetupKey { ok: boolean; error: string | null; refused: PaperCheck[]; type?: 'market' | 'limit' | 'stop'; price?: number | null }

// GET /api/forward/brief: the paper account's day or week, judged by plain rules (src/lemma/forwardtest/brief.py)
export type ForwardPeriod = 'day' | 'week'
export interface ForwardSetup extends PaperSetup {
  seen: number; kind: ScanKind | null; strategy_grade: Grade | null; risk: string | null; rr: number | null
  fired: boolean; met: number; total: number; why: string[] | null; flags: Record<string, boolean> | null
  /** null: what held at entry is not known */
  conditions: { name: string; note: string | null; kind: 'rule' | 'confluence'; ok: boolean }[] | null
  plan: { entry: number | null; stop: number | null; targets: number[] | null; manage: string | null }
}
interface ForwardTrade {
  id: string; symbol: string; market: string; side: Side; qty: number; entry: number; opened: number; currency: string | null
  order?: 'market' | 'limit' | 'near_miss' // missing in briefs saved before D-123, like the other fields marked D-123
  leverage: number | null; stop: number; target: number | null; first_stop: number; first_target: number | null; risk: number
  rr: number | null; setup: ForwardSetup | null; why: string; crowd: number; late_r: number | null
  best_r: number | null; worst_r: number | null; r: number | null; pnl: number | null; held: number
  /** trades from before D-128: the strategy's exit steps the price reached, which paper did not take */
  steps: string | null
  managed?: boolean; parts?: { t: number; price: number; qty: number }[] // D-128
}
export type ForwardStatus = 'No price' | 'Overdue' | 'Near stop' | 'Near target' | 'Gave back' | 'Working' | 'Losing' | 'Flat'
export interface ForwardOpen extends ForwardTrade { last: number | null; limit: number | null; status: ForwardStatus; advice: string }
export interface ForwardClosed extends ForwardTrade {
  exit: number; closed: number; reason: PaperReason; detail?: string | null; pnl: number; cost_r: number | null
  review: { causes: string[]; wrong: string[]; improve: string[]; conclusion: string } | null
}
/** How a strategy's Screener limit orders ended. per_order_r counts each unfilled one as 0R (cancelled ones are left out).
 *  dropped: the forward bot cancelled it because its plan left the scan; counted as unfilled. Missing before 2026-12-04. */
export interface ForwardFills {
  filled: number; expired: number; target: number; cancelled: number; dropped?: number; fill_pct: number | null; per_order_r: number | null
}
export interface ForwardUnfilled {
  id: string; symbol: string; market: string; side: Side; price: number; stop: number; target: number
  created: number; ended: number; reason: 'expired' | 'target' | 'cancelled' | 'dropped'; strategy: string | null; level: string | null
}
export interface ForwardStrategy {
  order?: 'market' | 'limit' | 'near_miss'; fills?: ForwardFills | null; levels_only?: boolean // D-123
  /** a strategy entered on a buy stop: how many of its orders filled (target is always 0 here) */
  stop_fills?: ForwardFills | null
  spec: string; name: string; market: string; tf: string; grade: Grade | null; exists: boolean; status: string | null
  retired: boolean; status_note: string | null; summary: string | null
  closed: number; wins: number; losses: number; win_pct: number | null; net_r: number; avg_r: number | null
  profit_factor: number | null; days: number; open: number; open_r: number
  backtest: { id: string; symbol: string; tf: string; expectancy_r: number; trades: number; grade: Grade | null } | null
  verdict: 'waiting' | 'losing' | 'early' | 'below_backtest' | 'no_backtest' | 'passed'
  why: string; causes: { id: string; text: string; n: number; fix: string }[]
  /** what the Strategy Lab is told; only when the strategy keeps losing or trails its backtest */
  request: string | null
}
export interface ForwardBrief {
  period: ForwardPeriod; key: string; start: number; end: number; as_of: number; made: number; final: boolean; timezone: string
  headline: string; attention: string[]
  summary: {
    closed: number; wins: number; losses: number; win_pct: number | null; net_r: number; avg_r: number | null
    profit_factor: number | null; open: number; open_r: number; opened: number
    money: { market: string; currency: string | null; start: number; equity: number; open_pnl: number; pnl: number }[]
  }
  days: { day: string; r: number | null }[]
  strategies: ForwardStrategy[]; open: ForwardOpen[]; closed: ForwardClosed[]; errors: Record<string, string>
  unfilled?: ForwardUnfilled[] // D-123: limit orders that ended unfilled in this period
  rules: { losing_trades: number; losing_days: number }
}
export interface ForwardList {
  briefs: { period: ForwardPeriod; key: string; start: number; end: number; closed: number; net_r: number; open: number }[]
  current: Record<ForwardPeriod, string>
}
// GET /api/screener/movers: the pump bot's live list of fast crypto movers (src/lemma/backtest/pumps.py)
export interface MoverRow {
  symbol: string; venues?: Venue[] | null; price: number; chg_1h: number | null; chg_24h: number | null; rvol_1h: number | null
  vlt_1h: number | null; funding_h: number | null; oi_chg_1h: number | null; value_24h: number | null
  stage: 'early' | 'extended' | 'dumping' | 'quiet'; bias: 'long' | 'short' | null; why: string
}
export interface Movers { as_of: string; venue: VenueScope; rows: MoverRow[]; rules: string }
/** The scan popup's Today view (src/lemma/screener/today.py): today's scans and every setup they matched. */
export interface TodayRow {
  avoid?: WeakQuarter | null // IDX: the warning as it stands now
  stock_rank?: StockRank | null; coin_rank?: CoinRank | null
  size_test?: SizeTest | null
  symbol: string
  venues?: Venue[] | null
  watch_only?: boolean
  name: string
  side: Side
  strategy: string
  spec: string
  strategy_grade: Grade | null
  tf: string
  fired: boolean // at its last sighting
  ever_fired: boolean
  met: number
  total: number
  grade: Grade
  risk: string
  rr: number | null
  plan: { entry: number | null; stop: number | null; targets: number[] }
  first: number // unix seconds
  last: number
  times: number // scans that listed it today
  listed_now: boolean // in the newest scan
}

export interface ScanToday {
  day: string
  timezone: string
  runs: { t: number; job_id: string; strategies: string[]; matches: number; partial: boolean }[]
  rows: TodayRow[]
}

/** Setup Watch (src/lemma/screener/watch.py): a new setup found by the background scan, shown in the bell. */
export interface SetupNote {
  id: string
  type: 'setup'
  time: number // unix seconds
  scan: string // 'idx:swing', 'crypto:intraday:binance', …
  market: ScreenerGroup
  kind: ScanKind
  venue: VenueScope | null
  symbol: string
  name: string
  side: Side
  strategy: string
  spec: string
  tf: string
  fired: boolean
  met: number
  total: number
  grade: Grade
  risk: string
  rr: number | null
  strategy_grade: Grade | null
  entry: number | null
  stop: number | null
  target: number | null
  targets: number[]
  read: boolean
}

export interface WatchSettings {
  enabled: boolean
  scans: Record<string, boolean>
  min_grade: 'A' | 'B' | 'C' | 'D'
  fired_only: boolean
  sides: Side[]
  max_per_scan: number
}

export interface WatchFeed {
  items: SetupNote[]
  unread: number
  settings: WatchSettings
  status: Record<string, { started: number | null; finished: number | null; job_id: string | null; error: string | null; found: number | null }>
  scans: string[]
}

export interface ScanJob {
  job_id: string; market: ScreenerGroup; kind: ScanKind; venue: VenueScope | null
  status: 'queued' | 'running' | 'done' | 'error'; started: number; finished?: number; error?: string
  progress: { done: number; total: number; stage: string }; result?: ScanResult
}
export interface QuickFilter { id: string; label: string; field: string; op: '>=' | '<=' | '>' | '<'; value: number; abs?: boolean; sort: string }
export type ScreenRow = Record<string, number | string | null> & { symbol: string; last: number; spark: number[]; venues?: Venue[] }
export interface ScreenTable {
  group: ScreenerGroup; venue?: VenueScope; listed?: Partial<Record<Venue, number>>; missing_venues?: Venue[]; market?: string; source: string; universe: number; as_of: string
  rows: ScreenRow[]; quick_filters: QuickFilter[]; stale: boolean; error: string | null
  missing?: string[]; behind?: string[]; session?: number
  /** stocks: time of the newest 1-minute bar in the table (Yahoo, about 10 min behind for IDX), unix s */
  live_at?: number | null
}

// GET /api/snapshot: the Home quote panel, from free daily bars only (no order book, broker or foreign-flow data).
export interface IdxLimits { ref: number; ara: number; arb: number; tick: number; valid_until: string; stale: boolean; provisional?: boolean } // provisional: the rule set is not yet confirmed by BEI (the 2027 symmetric bands)
export interface Level { price: number; label: string; dist_pct: number }
export interface Snapshot {
  avoid: DoNotHold | WeakQuarter | null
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

// GET /api/brief: the IDX end-of-day brief, built by code from free data with no AI (src/lemma/brief/build.py).
// Everything in it was known at 16:30 Jakarta on `date`. Picks are a ranked watchlist with measured odds: paper only.
export type BriefKind = 'intraday' | 'swing' | 'bagger'
export type BriefTier = 'priority' | 'speculative' | 'wait' | 'defensive'
export interface BriefLevel { price: number; why: string; pct: number } // pct: distance from the close
export interface BriefCandle { t: number; o: number; h: number; l: number; c: number; v?: number } // t: unix s, UTC midnight of the session
// distances are fixed at the close; the real entry is the next open, and stop and target move with it
export interface BriefPlan { kind: BriefKind; ref: number; atr: number; tick: number; stop_dist: number; target_dist: number; entry: number; stop: number; target: number; rr: number; max_days: number
  // take-profit levels, nearest first; the last one sells everything left. Absent on briefs saved before 2026-11-25
  targets?: BriefTarget[]; rr_blended?: number; target_from?: string }
export interface BriefTarget { label: string; price: number; gain_pct: number; r: number; lots: number | null; share: number; full_exit: boolean
  /** How often and how fast this strategy's backtest trades reached the level (backtest/timing.py); null without data. */
  timing?: { level_r: number; hit_pct: number; median_days: number | null; p25_days: number | null; p75_days: number | null; n: number } | null }
/** The strategy a pick came from, with the out-of-sample evidence behind its grade. */
export interface BriefPickStrategy { spec: string; name: string; tf: string; grade: Grade | null; score: number | null
  tested_on: string | null; oos_trades: number | null; oos_expectancy_r: number | null; oos_profit_factor: number | null }
export interface BriefStrategyRow extends BriefPickStrategy {
  kind: BriefKind; eligible: boolean; why: string
  /** This session's scan: stocks checked, setups fired, and the entry rule the fewest stocks met. Absent on older briefs. */
  today?: { scanned: number; fired: number; rule: string | null; pass: number | null }
}
export interface BriefPick {
  avoid?: WeakQuarter | null // IDX: the warning as it stands now
  symbol: string; ticker: string; name: string; kind: BriefKind; plan: BriefPlan; hold: string
  lots: number | null; position_value: number | null; loss_at_stop: number | null
  risk_ok: boolean; risk_checks: { label: string; pass: boolean }[]
  tier: BriefTier | 'not liquid'; flow_label: string; thesis: string; against: string
  strategy?: BriefPickStrategy; confluence?: number | null; invalidation?: string // absent on briefs saved before 2026-11-25
  // from 2026-11-28: the trade's own grade and risk (screener/tradegrade.py), conditions met, and the stop management
  trade_grade?: Grade; trade_score?: number; risk?: string; trade_why?: string; conditions_met_pct?: number | null
  stock_rank?: StockRank | null // swing picks from 2026-12-25
  manage?: string | null
  // from 2026-11-29 (D-113): picked by the Screener's scan. `fired` false = still setting up; `chart` only on hourly picks
  fired?: boolean; met?: number; total?: number; chart?: BriefPickChart; analysis?: BriefPickAnalysis
  // from 2026-12-05 (D-159): the stock's fundamental read, live brief only; `error` when Yahoo has no statements
  fundamentals?: BriefFundamentals | { error: string }
}
type Tone = 'good' | 'warn' | 'bad' | 'neutral'
/** research/fundamental.py: is the company strong, and what its record says about the next months and years. */
export interface BriefFundamentals {
  answer: 'Yes' | 'Partly' | 'No' | 'Not enough data'; tone: Tone; score: number | null; summary: string
  outlook: { horizon: string; label: string; tone: Tone; text: string }[]
  tiles: { label: string; value: string; note: string }[]
  dims: { name: string; score: number; why: string }[]
  flags: string[]; events: { date: string; title: string }[]
  as_of: string | null; currency: string; rules: string; note: string; sources: string[]; errors: string[]
}
/** An hourly pick's own chart, in Jakarta time. A daily pick uses its stock page's chart. */
export type BriefPickChart = Pick<BriefStock, 'candles' | 'ma20_line' | 'ma50_line' | 'ma200_line' | 'tick' | 'drawings' | 'supports' | 'resistances'>
/** The computed reading of a pick (brief/analysis.py): no AI, closed bars only. */
export interface BriefPickAnalysis {
  verdict: string; needs: string[]; optional: string[]; wrong: string[]; do: string; bar: 'hourly' | 'daily'
  reads: { label: string; tone: 'up' | 'dn' | null; text: string }[]
}
export interface BriefStock {
  symbol: string; ticker: string; name: string; close: number; change_pct: number; rvol: number | null
  ma20: number; ma50: number; atr_pct: number; flow5: number | null; flow20: number | null; flow_score: number | null
  flow_label: string; tags: string[]; average_cost: number | null; cost_gap_pct: number | null
  tier: BriefTier | 'not liquid'; supports: BriefLevel[]; resistances: BriefLevel[]; base_swing: { low: number; high: number } | null
  view: string; strategy: string; flow_note: string
  foreign_net?: number | null; foreign_net_5d?: number // rupiah, a proxy (foreign shares x close); only with the exchange's data
  candles: BriefCandle[]; ma20_line: (number | null)[]; ma50_line: (number | null)[]; ma200_line?: (number | null)[]; tick: number
  // painted by chart/tvdrawings.ts. `layer`: levels (rays, position box), fib, structure, trend, patterns. Briefs saved
  // before 2026-11-28 carry 130 bars, no layers and no MA200.
  drawings: (TvShape & { layer?: string })[]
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
    candles: BriefCandle[]; ma20_line: (number | null)[]; ma50_line: (number | null)[]; ma200_line?: (number | null)[]
    drawings?: (TvShape & { layer?: string })[] // fib, structure, trend, patterns (not in briefs saved before 2026-11-28)
  }
  morning_check: { if: string; sessions: number; up_rate: number | null; avg_move_pct: number | null }[]
  night_known: { spx_pct: number; bar_date: string } | null // the US session after this brief, once it has closed
  outside: { symbol: string; label: string; close: number; change_pct: number; bar_date: string }[]
  /** VIX known at the decision time, and the composite's next session by VIX handle (sessions before this brief only). */
  vix?: { close: number; change_pct: number; bar_date: string; handle: string; mood: string; spike: boolean
    by_handle: BriefVixRow[]; after_spike: BriefVixRow; all: BriefVixRow; series: [string, number][] } | null
  breadth: { stocks: number; advancers: number; decliners: number; unchanged: number; above_ma20_pct: number; above_ma50_pct: number; value: number; value_vs_20d: number; accumulation: number; distribution: number
    history?: { date: string; above20: number; above50: number }[] } // % of all IDX stocks above their own average, by session
  foreign: { buy: number; sell: number; net: number; net_5d: number; net_20d: number; history: { date: string; net: number }[]; top_buy: { ticker: string; net: number }[]; top_sell: { ticker: string; net: number }[]
    /** Most active brokers, market-wide. `value` is buys plus sells: the exchange's public file does not split the two. */
    brokers?: { rows: { code: string; name: string; type: string | null; value: number; share_pct: number; freq: number }[]
      firms: number; total: number; by_type_pct: Record<string, number> | null; split: boolean } | null } | null
  /** The measured daily view (src/lemma/brief/outlook.py). Absent on briefs saved before 2026-11-25. */
  outlook?: BriefOutlook | null
  /** The day in words, levels and scenarios (src/lemma/brief/story.py). Absent on briefs saved before 2026-11-26. */
  story?: BriefStory | null
  picks: Record<BriefKind, BriefPick[]>; risk_map: Record<BriefTier, string[]>; stocks: BriefStock[]
  /** Which strategies may feed the picks (grade `min_grade` or better) and why there are none when there are none. */
  pick_rules?: { source?: 'screener' | 'strategies'; min_grade: Grade; note: string; strategies: BriefStrategyRow[]; max: Record<BriefKind, number> }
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
    held50: OutlookHeld; held80: OutlookHeld; finding: string
    /** round 12: the model's own band before the live correction (`low80`/`high80` are corrected) */
    held50_model?: OutlookHeld; held80_model?: OutlookHeld; low80_model?: number; high80_model?: number }
  regime: { line: string; checked: number; conditions: { key: string; if: string; sessions: number; up_rate: number; avg_move_pct: number; avg_abs_pct: number; thin: boolean }[] }
  direction_at_close: { edge: boolean; up_rate: number; sessions: number; finding: string }
  morning: { at: string; reading: string; range_by_night_finding: string
    by_night: { if: string; sessions: number; up_rate: number | null; avg_move_pct: number | null; avg_abs_pct: number | null
      open_sessions: number; open_thin: boolean; avg_gap_pct: number | null; open_to_close_up_rate: number | null }[]
    follow_night_close: { hit_rate: number; sessions: number }; follow_night_open_to_close: { hit_rate: number; sessions: number }
    range_by_night: { if: string; sessions: number; low50: number; high50: number; low80: number; high80: number }[] }
  open_habit: { since: string; sessions: number; gap_up_rate: number; avg_gap_pct: number; open_to_close_up_rate: number; avg_open_to_close_pct: number }
}

// GET /api/stock/analysis: one IDX stock for the Brief's "Stock analysis" tab (src/lemma/research/stock.py). Free data, no AI.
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
export interface MemoPeriod { period: string; revenue: number | null; operating: number | null; profit: number | null; cash: number | null }
/** The research file's text and figures (src/lemma/research/memo.py). */
export interface StockMemo {
  unit: string; years: MemoPeriod[]; quarters: MemoPeriod[]; chapters: { id: string; title: string; lead: string; paras: string[] }[]
  grid: { title: string; base: string; columns: string[]; rows: { profit: string; cells: { price: number; pct: number }[] }[] } | null
  strength: { answer: string; tone: PackTone; score: number | null; summary: string; rules: string; note: string
    outlook: { horizon: string; label: string; tone: PackTone; text: string }[]; dims: { name: string; score: number; why: string }[] } | null
  bull: string[]; bear: string[]
}
/** GET /api/horizons?group= and `horizons` on the stock and coin analysis: where a price may close in 1 day to 3 years.
 *  Shape fixed in scripts/research/horizons/CONTRACT.md. With unit `bp` the price and the bounds are a yield in percent. */
export interface HorizonRecord { held80: number; forecasts: number; periods: number; from: string; to: string; hit: number | null; hit_base: number | null }
export interface HorizonRow {
  span: string; label: string; until: string
  lo80: number; lo50: number; mid: number; hi50: number; hi80: number // price levels, for the close on `until` only
  p_up: number | null; base_up: number | null // shares, 0 to 1; null when there is too little past for any chance
  base_ok?: boolean | null // true: the past share of rises beat a coin flip on later years, so it may be shown as a chance
  call: 'up' | 'down' | null; edge: boolean; range_ok: boolean
  judge: 'ok' | 'few' // few: under 10 test periods that do not overlap
  record: HorizonRecord | null; note: string
}
export interface Horizons {
  past?: [number, number][] // recent daily closes: [unix seconds, close]
  floor?: PriceFloor // absent on analyses saved before 2026-12-25
  symbol: string; name: string; as_of: string; price: number; unit: 'pct' | 'bp'; verdict: string; rows: HorizonRow[]; method: string; source: string
}
export type HorizonGroup = 'idx' | 'crypto' | 'world'
export interface HorizonsAnswer { group: HorizonGroup; made_at: string | number; items: Horizons[] }

export interface StockAnalysis {
  avoid?: WeakQuarter | null // IDX: the warning as it stands now
  horizons?: Horizons | null // absent on analyses saved before 2026-12-24
  symbol: string; ticker: string; name: string; as_of: string; built_at: string; stale: boolean; errors: string[]; sources: string[]
  /** the concept library read on the last closed bar (absent on analyses saved before 2026-12-05) */
  concepts?: ConceptTable | null
  /** How the stock moved with the IHSG over the last 250 sessions (absent on analyses saved before 2026-11-26). */
  /** time-series tests on the stock's own closes (research/stock.py statistics); null under 250 sessions */
  statistics?: { from: string; sessions: number; regime: QuantDiagnostics['regime']; hurst: number | null; vr: QuantDiagnostics['vr']
    lb_returns: QuantDiagnostics['lb_returns']; lb_squared: QuantDiagnostics['lb_squared']; jb: QuantDiagnostics['jb']
    readings: QuantDiagnostics['readings']; fits?: string; flat_share: number; stale_warning: boolean } | null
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
  /** the research file (absent on analyses saved before 2026-12-23) */
  memo?: StockMemo | null
  company: StockSection | null; ownership: StockSection | null; financials: StockSection | null
  /** Where the profit came from, claims ahead of the shareholder, a checklist score (absent on analyses saved before 2026-11-26). */
  quality?: StockSection | null
  /** Action by price band, from closed daily bars (absent on analyses saved before 2026-11-26). */
  bands?: (StockTable & { now: string }) | null
  actions: (StockSection & { upcoming: StockAction[]; history: StockAction[]; kinds: string[] }) | null
  unavailable: { panel: string; why: string; needs: string }[]
}

// GET /api/research/pack: the Research Analyst's report numbers, built by code from free data (src/lemma/research/pack.py)
export type PackTone = 'good' | 'bad' | 'warn' | 'neutral'
export interface PackLevel { key: string; label: string; price: number; low?: number | null; pct: number; kind: 'entry' | 'stop' | 'target' | 'level' }
export interface PackFlowSession { date: string; value: number; net: number; large_net: number; tiers: Record<'large' | 'medium' | 'small', { in: number; out: number }> }
export interface ResearchPack {
  avoid?: DoNotHold | WeakQuarter | null // absent on packs saved before 2026-12-25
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

/** GET/POST /api/crypto-brief (src/lemma/brief/crypto.py): is Bitcoin bull or bear, and are alts. A vote of null means the check had no data: it is not neutral. */
export type CryptoVote = 'bull' | 'bear' | 'neutral' | null
export interface CryptoCheck { id: string; label: string; vote: CryptoVote; value: string; why: string }
export interface CryptoGroup { id: string; label: string; vote: CryptoVote; checks: CryptoCheck[] }
export interface CryptoEvidenceRow {
  period: string; verdict: 'bull' | 'bear' | 'mixed'; days: number; runs: number
  next_7d_pct: number | null; up_7d_pct: number | null; next_30d_pct: number | null; up_30d_pct: number | null
}
export interface CryptoSide {
  verdict: 'bull' | 'bear' | 'mixed' | null; lean: 'bull' | 'bear' | null; net: number; groups_voting: number
  price: number | null; change_30d_pct: number | null; groups: CryptoGroup[]
  against: string[]; flips: string[]; since: string | null
  evidence: { result: string; note: string; rows: CryptoEvidenceRow[] } | null
}
/** One hour ahead: the chance its close is above the last one, and 10% to 90% ranges in % from the last close. */
export interface CryptoHour {
  h: number; p_up: number; call: 'up' | 'down' | null; model?: string
  close_model?: [number, number] // round 12: the model's band before the live correction (`close` is corrected)
  close: [number, number]; high?: [number, number]; low?: [number, number] // high and low: Bitcoin only
  test: { hit: number; rule_hit: number; hit_2026: number; rule_hit_2026: number }
}
export interface CryptoRecord { n: number; hit_pct: number; calls: number; calls_hit_pct: number | null; band_pct: number }
export interface CryptoForecast {
  as_of: number; price: number; trained_to: string
  candles: [number, number, number, number, number][] // time, open, high, low, close
  sides: Partial<Record<'btc' | 'alts', { hours: CryptoHour[]; record: CryptoRecord | null; bands_live?: BandLive[]; tournament?: Tournament }>>
}
/** The next UTC daily candle (src/lemma/brief/crypto_daily.py). Ranges are 10% to 90%, in % from `price`. `call` is set
 *  only when the direction passed its test (`gate`); `test` is that one read of 2024-01 to 2026-11. */
export interface CryptoDaySide {
  p_up: number; call: 'up' | 'down' | null; gate: 'passed' | 'failed'; note: string | null
  p_up_model?: number; model?: string; bands_live?: BandLive[]; tournament?: Tournament // round 12
  close: [number, number]; high?: [number, number]; low?: [number, number] // high and low: Bitcoin only
  record: { n: number; hit_pct: number; band_pct: number } | null
  test: { n: number; hit: number; rule: string; rule_hit: number; shuffle_p: number; hit_2026: number; base_2026: number
    bands: Partial<Record<'close' | 'high' | 'low', { cover: number; n: number; gate: string }>> }
}
/** Round 12 (src/lemma/brief/tournament.py): a call's champion and its shadow challengers, scored live. Fractions. */
export interface ModelShare { n: number; hit: number | null; ci: [number, number] | null }
export interface Challenger extends ModelShare {
  model: string; champion_hit: number | null; commoner: number | null; right_where_champion_wrong: number; wrong_where_champion_right: number
  p: number; p_holm: number; passes: boolean; status: 'shadow' | 'promoted'; since: number
  history: { design?: Record<string, unknown>; spent?: { label: string; n: number; hit_champion: number; hit_challenger: number; p_times_looks: number } } | null
}
export interface Tournament {
  family: string; target: string; min_n: number; rule: string; logged: number; promoted: string | null
  champion: (ModelShare & { up_share: number | null }) | null; challengers: Challenger[]; not_admitted: string[]; shadow: string[]
}
/** Round 12 (src/lemma/brief/conformal.py): a band's live share held, the model's own and the corrected one. */
export interface BandLive {
  h?: number; what?: string; n: number; q: number; model_held: number | null; adjusted_held: number | null
  model_ci: [number, number] | null; adjusted_ci: [number, number] | null
}
export interface CryptoDaily { as_of: number; target_close: number; made_at: number; price: number; trained_to: string; sides: Partial<Record<'btc' | 'alts', CryptoDaySide>> }
export interface CryptoBrief {
  key: string; made_at: number; bar: string; live: boolean; headline: string
  /** the close it was made from, and the next hours (hourly briefs only); missing on briefs saved before 2026-12-01 */
  as_of?: number; forecast?: CryptoForecast | null
  /** the next daily candle, made once after 00:00 UTC (hourly briefs from 2026-12-09) */
  forecast_daily?: CryptoDaily | null
  btc: CryptoSide; alts: CryptoSide; sources: string[]; errors: string[]
}
export interface CryptoBriefAnswer { brief: CryptoBrief | null; keys: { key: string; made_at: number; live: boolean }[] }

/** GET/PUT /api/forward-bot?market= (src/lemma/forwardtest): a market's paper bot that scans, lets an agent pick, and
 * places paper orders. crypto (D-124) or idx (D-163, the ledger's IDX account). */
export type BotMarket = 'crypto' | 'idx'

/** GET /api/onchain: the Insider screen (src/lemma/data/onchain, free public sources, no AI). */
export interface OnchainSide { addr: string | null; owner: string | null; kind: string | null; learned: boolean; n: number; times: number }
export interface OnchainMove {
  chain: 'btc' | 'eth'; asset: string; id: string; log?: number | null; seen: number; status: 'observed' | 'confirmed'
  block: number | null; amount: number; usd: number | null; from: OnchainSide; to: OnchainSide; shape: string
  flow: 'to exchange' | 'from exchange' | 'exchange to exchange' | 'internal' | null; ex_in: number; ex_out: number; risk: string | null
}
export interface OnchainSource { id: string; name: string; via: string; status: 'idle' | 'connecting' | 'live' | 'down'; last: number | null; note: string | null; count: number }
export interface SmartCoin { coin: string; long_usd: number; short_usd: number; n_long: number; n_short: number; net_usd: number }
export interface SmartPosition { coin: string; side: 'long' | 'short'; usd: number; entry: number; upnl: number; lev: number | null; liq: number | null; rank: number; addr: string; name: string | null }
export interface SmartEvent { asset: string; kind: 'opened' | 'closed' | 'flipped' | 'added' | 'cut'; side: 'long' | 'short'; usd: number; rank: number; addr: string; name: string | null; seen: number }
export interface CrowdRow { coin: string; top_long: number | null; top_long_day: number | null; accounts_long: number | null; accounts_long_day: number | null; taker: number | null; at: number | null }
export interface StableRow { symbol: string; supply: number; d1: number; d7: number }
export interface OnchainFlow { in: number; out: number; net: number; moved: number; labelled: number; n: number }
export interface Onchain {
  watching: boolean; now: number; sources: OnchainSource[]; price: Record<string, number>
  blocks: { height: number; id: string; time: number | null; txs: number | null; pool: string | null }[]
  btc: OnchainMove[]; eth: OnchainMove[]; counts: { btc: number; eth: number }; flows: Record<string, OnchainFlow>
  smart: { at: number; traders: number; coins: SmartCoin[]; biggest: SmartPosition[]; net_usd: number } | null
  smart_events: SmartEvent[]; crowd: CrowdRow[] | null; stables: { assets: StableRow[]; total: StableRow } | null
  core: { desks: { id: string; name: string; events: number }[]; assets: { id: string; events: number }[]; links: { desk: string; asset: string; n: number }[] }
  labels: { wallets: number; kinds: Record<string, number>; learned: number; commit: string | null; fetched: string | null; packs: number }
  config: { btc_min: number; usd_min: number; watch_minutes: number; keep_hours: number }
}
export type BotKind = 'intraday' | 'swing'
export type BotStage = 'paused' | 'waiting' | 'scanning' | 'picking' | 'placing'
export type BotSizeTier = 'high' | 'medium' | 'low'
export interface BotPick {
  symbol: string; side: Side; kind: string; strategy: string; strategy_grade: string | null; tf: string; watch_only: boolean
  rr: number | null; confluence: number; confluence_of: number; points: { label: string; ok: boolean }[]
  /** flat: a strategy taken on every signal at a fixed risk, without the agent (bot.FLAT, D-177) */
  confidence: BotSizeTier | 'flat'; size: BotSizeTier | 'flat'; risk_pct: number; why: string; against: string; ok: boolean; error: string | null
  /** limit: an untested limit plan with no strategy, waiting at `price` (D-133); missing on picks from before it.
   * near_miss: an IDX setup that had not fired, bought at market at the low size (2026-12-13) */
  order?: 'market' | 'limit' | 'near_miss'; price?: number | null
}
/** What one of a check's scans did: only `kind` and `error` when it failed. `dropped`: why setups were left out, with counts. */
export interface BotScan {
  kind: string; error?: string; scanned?: number | null; universe?: number | null; strategies?: number; fired?: number; offered?: number
  dropped?: Record<string, number>; plans?: number; plans_offered?: number
  /** IDX: offered setups that had not fired, bought at market as near-misses (2026-12-13) */
  near_misses?: number
}
/** A limit order the bot cancelled because its plan left this check's scan; ok false: it filled or ran out first. */
export interface BotCancel { symbol: string; side: Side; kind: string; price: number; ok: boolean; error: string | null }
export interface BotRunRow {
  id: string; started: number; finished: number | null; kinds: string[]; found: number; candidates: number
  market: { btc: string | null; alts: string | null; key: string } | null
  note: string | null; error: string | null; picks: BotPick[]; scans?: BotScan[]; cancelled?: BotCancel[]
}
export interface ForwardBotState {
  market: BotMarket; running: boolean; every_min: 30 | 60; kinds: string[]; stage: BotStage; stage_note: string | null; next_at: number | null
  ai: { model: string; calls_per_day: number; calls_today: number; cost_today_usd: number | null }
  sizes: { high: number; medium: number; low: number; cap: number }
  open: { positions: number; orders: number; risk_pct: number | null }
  runs: BotRunRow[]
  /** early exits: the switch, how many bot trades closed early, and the rules config/screener.yaml runs (only measured ones) */
  early?: { on: boolean; closed: number; rules: { id: string; label: string; groups: string[]; on: boolean }[] }
}
export interface ForwardBotPatch { running?: boolean; every_min?: 30 | 60; kinds?: BotKind[]; early?: boolean; early_rules?: Record<string, boolean> }

export class ApiError extends Error {
  // `errors`: the list some routes add (an agent-file save names each registry error it would cause)
  constructor(message: string, readonly status: number, readonly errors: string[] = []) { super(message) }
}

/** Stock analysis builds took 4-11 s, and 28 s beside the Brief's other first-load requests (measured 2026-12-04);
 *  one stuck API worker took over 4 minutes, so the tab stops waiting here and offers Try again. */
// The concept spine (src/lemma/research/concepts.py): one row per idea in config/concepts.yaml, read on the last
// closed bar and joined to what was measured for it in this market. On the stock and coin analysis pages.
export interface ConceptRow {
  id: string; name: string; note: string | null
  states: { state: string; side: 'long' | 'short' | null; on: boolean | null; why?: string }[]
  active: string[]; sides: ('long' | 'short')[]
  /** what the vault notes state for this idea in this market, quoted word for word (config/evidence.yaml);
   *  several results that disagree give `mixed`, and `rows` keeps each one */
  evidence: (MeasuredRow & { rows: MeasuredRow[] }) | null
  strategies: { spec: string; name: string; status: string; grade: Grade | null; oos_trades: number | null
    oos_expectancy_r: number | null; tested_on: string | null; fired: boolean | null }[]
  /** strategies still running / retired or rejected; `best_grade` counts the running ones only */
  live: number; dropped: number; best_grade: Grade | null
}
/** One quoted result. `note` is the concept note it belongs to, `source` the vault note that holds the quote. */
export interface MeasuredRow { verdict: 'holds' | 'fails' | 'mixed' | 'untested'; note: string; quote: string
  basis: 'measured' | 'literature'; source: string }
export interface ConceptTable { market: Market; rows: ConceptRow[]; headline: string | null; warnings: string[]
  /** results for this market that are about no library concept (anomalies, macro, exits, sizing) */
  also: MeasuredRow[]
  counts: { concepts: number; active: number; active_failed: number; active_backed: number }; note: string }

// GET /api/coin/analysis: one Binance or Bybit coin (src/lemma/research/coin.py). Free public data, no AI.
export interface CoinSetupRow { spec: string; name: string; tf: string; grade: Grade | null; eligible: boolean; oos_trades: number | null
  oos_expectancy_r: number | null; tested_on: string | null; fired: boolean | null; fired_long: boolean | null; fired_short: boolean | null; error: string | null }
export interface CoinPlan { strategy: { name: string; grade: Grade | null; spec: string }; side: 'long' | 'short'; entry: number; stop: number
  target: number | null; rr: number | null }
export interface CoinAnalysis {
  horizons?: Horizons | null // absent on analyses saved before 2026-12-24
  symbol: string; as_of: string; built_at: string; errors: string[]; sources: string[]
  summary: StockAnalysis['summary']
  performance: { rows: { period: string; change_pct: number; low: number; low_date: string; high: number; high_date: string }[]
    last: number; listed_days: number; from_52w_high_pct: number; from_52w_low_pct: number }
  statistics: StockAnalysis['statistics']
  /** null when the coin has no Binance perpetual; a single figure is null when its source has no row */
  derivatives: { funding_7d_pct_8h: number | null; funding_rank_180: number | null; basis_1d_pct: number | null
    taker_buy_share: number | null; funding_yearly_pct: number | null; note: string } | null
  market: { btc_above_200d: boolean; btc_above_50d: boolean | null; note: string } | null
  setups: { min_grade: Grade; strategies: CoinSetupRow[]; plans: CoinPlan[]; retired: number; note: string }
  concepts: ConceptTable | null
  pack: ResearchPack | null
}

// GET /api/avgdown: average-down maths for one losing long (src/lemma/portfolio/average_down.py). Advice only.
export interface AvgDownStage { n: number; pct: number; trigger: string; state: string; lots: number; shares: number; value: number
  avg_after: number; breakeven_after: number; loss_at_cancel_after: number | null; loss_at_cancel_after_pct_equity: number | null
  tranche: { reward_risk: number | null; needs_hit_rate: number | null } | null }
export interface AvgDown {
  symbol: string; market: Market; currency: string; lot_size: number; move: string; why: string[]; not_checked: string[]
  position: { shares: number; lots: number; avg: number; cost: number; price: number; value: number; pnl: number; pnl_pct: number
    recovery_gain_pct: number; breakeven: number; rebound_to_breakeven_pct: number; cancel: number | null
    loss_at_cancel: number | null; loss_at_cancel_pct_equity: number | null; breakeven_odds_no_edge: number | null }
  checks: { id: string; label: string; pass: boolean | null; value: number | string | null; limit: number | string | null }[]
  stages: AvgDownStage[]; targets: number[]
  bar: { date: string; close: number; below_high_52w_pct: number; return_6m_pct: number | null; above_sma20: boolean
    above_sma200: boolean | null; next_session_floor?: number }
}
export interface AvgDownAsk { avg: number; size: number; unit: 'lots' | 'shares'; cancel?: number; equity?: number; stages: string[]; targets: number[] }

/** Speech to text on this computer (D-227). `running`: the one model download, `bytes` of `size` so far. */
/** A spoken trade as planner fields: `said` replaces what is there, `drafted` is the AI's wording for parts he left out. */
export interface SpokenPlan { symbol: string; said: Partial<PlanDraft>; drafted: Partial<PlanDraft>; equity: string | null; notes: string[] }
export interface VoiceStatus { supported: boolean; ready: boolean; running: boolean; bytes: number; size: number; error: string | null }

export const STOCK_WAIT_S = 90

const LONGEST_GET = 120_000 // no answer by then: the backend is stuck, and the screen says so instead of waiting for ever
const PAPER_WAIT = 60_000
/** Set by fetchCached while it starts a request, so a request nobody waits for any more can be dropped. */
let dropped: AbortSignal | null = null
const DROPPED = -1 // the status of a request we dropped ourselves

export async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const limit = init?.signal ?? (!init?.method ? AbortSignal.timeout(LONGEST_GET) : path.startsWith('/api/paper') ? AbortSignal.timeout(PAPER_WAIT) : null)
  const signals = [limit, dropped].filter((x) => x !== null)
  let res: Response
  try {
    res = await fetch(path, { ...init, signal: signals.length ? AbortSignal.any(signals) : null })
    if (res.ok) return await res.json() as T
  } catch (e) {
    if (e instanceof DOMException && e.name === 'TimeoutError')
      throw new ApiError('The backend gave no answer in time; it may be stuck. Try again, or restart it (`make api`, or reopen the app).', 0)
    if (e instanceof DOMException && e.name === 'AbortError') throw new ApiError('No longer needed.', DROPPED)
    throw new ApiError('The backend is not answering. Start it with `make api`, or reopen the app.', 0)
  }
  const body = await res.json().catch(() => null)
  const d = body?.detail
  const detail = typeof d === 'string' ? d : typeof d?.message === 'string' ? d.message : `Request failed (${res.status}).`
  throw new ApiError(detail, res.status, Array.isArray(d?.errors) ? d.errors.map(String) : [])
}

const pause = (ms: number) => new Promise((r) => setTimeout(r, ms))

/** Passes a live run's events to `onEvent`, from the first one on, and resolves when the run ends. Short questions instead of
 *  one open stream: a browser gives the backend six connections, and a stream kept one of them for up to half an hour. */
async function followRun(key: string, onEvent: (e: LiveEvent) => void): Promise<void> {
  for (let seen = 0, misses = 0; ;) {
    let got: { events: LiveEvent[]; ended: boolean } | null = null
    try {
      got = await request(`/api/bots/live/${encodeURIComponent(key)}?after=${seen}`, { signal: AbortSignal.timeout(20_000) })
      misses = 0
    } catch (e) {
      if (e instanceof ApiError && e.status === 404) throw new ApiError('The backend restarted, and that ended this run. Ask again.', 410)
      if (++misses > 100) throw e // about five minutes without an answer
    }
    if (got) {
      seen += got.events.length
      got.events.forEach(onEvent)
      if (got.ended) return
    }
    await pause(got ? 800 : 3000)
  }
}

async function streamBotRun(id: string, task: string, onEvent: (e: LiveEvent) => void): Promise<void> {
  const { key } = await post<{ key: string }>(`/api/bots/${encodeURIComponent(id)}/start`, { task })
  onEvent({ type: 'live', key })
  await followRun(key, onEvent)
}

const post = <T,>(path: string, body: unknown) =>
  request<T>(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })

// Brief → World week (GET /api/brief/week, src/lemma/brief/week.py). A move is in the unit of its `kind`.
export type WeekKind = 'pct' | 'bp' | 'pts'
export interface WeekRow { key: string; name: string; kind: WeekKind; last: number; wk: number | null; m1: number | null; m3: number | null; ytd: number | null; z: number | null; pos52: number | null }
export interface WeekSection {
  id: string; title: string; what: string; means: string; rows: WeekRow[]
  chart: { mode: 'rebased' | 'level'; lines: { key: string; label: string; pts: [number, number][] }[]; week: [number, number] }
}
/** What the subject market did the week after earlier weeks like this one, against every week of the same span. */
export interface WeekAfter { n: number; weeks: number; kind: WeekKind; from: string | null; mean?: number; up?: number; base_mean?: number; base_up?: number; t?: number; differs?: boolean }
export interface WeekTheme {
  id: string; tag: string; title: string; what: string; means: string; strength: number; subject: string; after: WeekAfter
  legs: { key: string; name: string; move: number; kind: WeekKind; z: number }[]
}
export interface WeekCall {
  key: string; name: string; group: string; kind: WeekKind; last: number; p_up: number; side: 'up' | 'down'; call: 'Up' | 'Down' | 'No call'; strength: number
  record: { n: number; from?: string; to?: string; hit?: number; always_up?: number; base?: number; p_value?: number | null; edge?: boolean
    sure?: { n: number; share: number; hit: number | null } | null; since?: { n: number; hit: number; always_up: number } | null }
  drivers: { label: string; z: number; push: number }[]
  range: { lo: number; hi: number; lo_level: number; hi_level: number; n: number; inside: number | null }
  sofar: { move: number; last: number; asof: string } | null
  past: { week: string; p_up: number; move: number; hit: boolean }[]
}
/** `by_desk`: the World Desk wrote it, so Rebuild may write it again. */
export interface Thesis { markdown: string; path: string; saved_at: string; by_desk?: boolean }
/** POST /api/brief/week/thesis: the newest finished week's thesis, the live run writing it, or why nobody is. */
export interface ThesisState { week: string; thesis: Thesis | null; key: string | null; problem: string | null }
export interface WorldWeek {
  /** `sofar`: the running week. Then `asof` is the newest close most markets have, `behind` names those not there yet,
   *  `prior` is the Friday the moves start from, and the calls are the finished week's, made for this week. */
  week: { end: string; start: string; iso: string; next_start: string; next_end: string; sofar?: boolean; prior?: string; asof?: string; behind?: string[] }
  built_at: string; headline: string; sections: WeekSection[]; themes: WeekTheme[]; calls: WeekCall[]
  regime: { score: number; label: string; on: number; off: number; of: number; history: [number, number][]
    gauges: { name: string; move: number | null; kind: WeekKind; z: number | null; vote: number | null }[]
    after: (WeekAfter & { bucket: string; now: boolean })[] }
  scoreboard: { weeks: string[]; n: number; hit: number | null; edge_markets: string[]; by_chance: number }
  positioning?: { asof: string; what: string; means: string; rows: { key: string; label: string; net: number | null; net_chg: number | null; net_pct_oi: number | null; index_6m: number | null; index_3y: number | null }[] }
  sentiment?: { asof: string; what: string; means: string; rows: { key: string; name: string; group: string; value: number | null; unit: string; pct_now: number | null; pct_1m: number | null }[] }
  curve?: { maturities: string[]; rows: { label: string; date: string; yields: (number | null)[] }[] }
  calendar?: { source: string; events: { title: string; currency: string; time: number; impact: string; forecast: string | null; previous: string | null }[] }
  idx?: { days: number; sectors: { name: string; wk: number; weight: number }[]; foreign?: { date: string; net: number }[]; foreign_week?: number }
  missing: string[]; sources: string[]; dates: string[]
  method: { min_train: number; refit: number; ridge: number; thresh: number; features: string[]; test_from: string; band: [number, number] }
  thesis: Thesis | null
}

/** The backend takes at most 50 symbols at once; a longer watchlist is asked for in parts. */
const by50 = <T,>(symbols: string[], ask: (part: string) => Promise<T>) =>
  Promise.all(Array.from({ length: Math.ceil(symbols.length / 50) }, (_, i) => ask(encodeURIComponent(symbols.slice(i * 50, i * 50 + 50).join(',')))))

export const api = {
  meta: () => request<Meta>('/api/meta', { signal: AbortSignal.timeout(20_000) }),
  /** `end` (unix s, exclusive) asks for the bars before it: scrolling back past the loaded window. */
  candles: (symbol: string, tf: string, bars = 500, end?: number, init?: RequestInit) =>
    request<Candles>(`/api/candles?symbol=${encodeURIComponent(symbol)}&tf=${tf}&bars=${bars}${end === undefined ? '' : `&end=${end}`}`, init),
  structureMap: (symbol: string, tf: string, bars = 1000) =>
    request<StructureMap>(`/api/structure-map?symbol=${encodeURIComponent(symbol)}&tf=${tf}&bars=${bars}`),
  quotes: (symbols: string[]) => by50(symbols, (s) => request<{ quotes: Quote[] }>(`/api/quotes?symbols=${s}`)).then((all) => ({ quotes: all.flatMap((r) => r.quotes) })),
  symbolDetails: (symbol: string) => request<SymbolDetailsData>(`/api/symbol-details?symbol=${encodeURIComponent(symbol)}`),
  /** the panel's news card: the newest few headlines, no AI */
  newsLatest: (symbol: string) => request<NewsSearch>(`/api/news/search?symbol=${encodeURIComponent(symbol)}&hours=72&limit=8`),
  tvDrawings: (symbol: string) => request<TvDrawings>(`/api/tv-drawings?symbol=${encodeURIComponent(symbol)}`),
  sparklines: (symbols: string[]) => by50(symbols, (s) => request<{ sparks: Spark[] }>(`/api/sparklines?symbols=${s}`)).then((all) => ({ sparks: all.flatMap((r) => r.sparks) })),
  strategies: () => request<{ strategies: Strategy[] }>('/api/strategies'),
  paperBooks: () => request<{ books: CodedStrategy[] }>('/api/paper-books'),
  backtests: () => request<{ backtests: BacktestSummary[] }>('/api/backtests'),
  strategyGrades: () => request<{ grades: StrategyGrade[] }>('/api/strategies/grades'),
  backtest: (id: string) => request<Backtest>(`/api/backtests/${encodeURIComponent(id)}`),
  liquidations: (symbol: string) => request<LiqMap>(`/api/crypto/liquidations?symbol=${encodeURIComponent(symbol)}`),
  quant: {
    meta: () => request<QuantMeta>('/api/quant/meta'),
    distribution: (asset: string) => request<QuantDistribution>(`/api/quant/distribution?asset=${encodeURIComponent(asset)}`),
    returns: () => request<QuantReturns>('/api/quant/returns'),
    worldMarkets: () => request<QuantWorldMarkets>('/api/quant/world-markets'),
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
    risk: (asset: string) => request<QuantRisk>(`/api/quant/risk?asset=${encodeURIComponent(asset)}`),
    pair: (key: string) => request<QuantPair>(`/api/quant/pair?pair=${encodeURIComponent(key)}`),
    credit: () => request<QuantCredit>('/api/quant/credit'),
    sentiment: () => request<QuantSentiment>('/api/quant/sentiment'),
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
  planSpoken: (body: { text: string; symbol: string; draft: PlanDraft }) => post<SpokenPlan>('/api/plan/spoken', body),
  // reads took 2.9 s warm and 6.2 s cold (27 s before ccxt_client loaded each venue once, 2026-12-04); a read that never
  // answered kept the panel, the chart's paper lines and the Screener's Paper buttons empty, as they share one request
  /** the bots' ledger in totals: closed results only, no prices, answers at once */
  paperSummary: () => request<{ accounts: Record<string, { start: number; realized: number; trades: number; wins: number; open: number }>; orders: number }>('/api/paper/summary'),
  paper: () => request<PaperBook>('/api/paper', { signal: AbortSignal.timeout(60_000) }),
  paperHand: () => request<PaperBook>('/api/paper/hand', { signal: AbortSignal.timeout(60_000) }),
  paperSetups: (items: SetupKey[], job_id: string | null) => post<{ results: PaperSetupResult[] }>('/api/paper/setups', { items, job_id }),
  forwardBriefs: () => request<ForwardList>('/api/forward/briefs'),
  forwardBrief: (period: ForwardPeriod, key: string, refresh = false) =>
    request<ForwardBrief>(`/api/forward/brief?period=${period}&key=${encodeURIComponent(key)}${refresh ? '&refresh=1' : ''}`),
  paperOrder: (body: PaperOrderIn) => post<PaperPlaced>('/api/paper/orders', body),
  forwardBot: (market: BotMarket = 'crypto') => request<ForwardBotState>(`/api/forward-bot?market=${market}`),
  /** watch=false reads without starting the live feeds (the hub's tile) */
  onchain: (watch = true) => request<Onchain>(`/api/onchain?watch=${watch}`),
  forwardBotSet: (patch: ForwardBotPatch, market: BotMarket = 'crypto') =>
    request<ForwardBotState>(`/api/forward-bot?market=${market}`, { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(patch) }),
  cryptoBrief: (key?: string) => request<CryptoBriefAnswer>(`/api/crypto-brief${key ? `?key=${encodeURIComponent(key)}` : ''}`),
  /** Builds a live (provisional) brief now: up to a minute. */
  cryptoBriefBuild: () => post<CryptoBriefAnswer>('/api/crypto-brief', {}),
  paperCancel: (id: string) => request<{ ok: boolean }>(`/api/paper/orders/${encodeURIComponent(id)}`, { method: 'DELETE' }),
  /** `at`: the price on screen, used for Rassam's own positions (a bot's closes at the next bar's open) */
  paperClose: (id: string, at: number | null = null) => post<{ ok: boolean }>(`/api/paper/positions/${encodeURIComponent(id)}/close`, { at }),
  paperReverse: (id: string, at: number | null = null) => post<PaperPlaced>(`/api/paper/positions/${encodeURIComponent(id)}/reverse`, { at }),
  paperAmend: (id: string, body: { stop?: number; target?: number }) =>
    request<{ ok: boolean }>(`/api/paper/positions/${encodeURIComponent(id)}`, { method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }),
  bots: () => request<{ bots: Bot[] }>('/api/bots'),
  workflows: () => request<{ workflows: Flow[] }>('/api/workflows'),
  events: () => request<{ now: number; events: UpcomingEvent[]; error: string | null }>('/api/events'),
  topAlerts: (watch: boolean) => request<{ now: number; items: BigMoment[] }>(`/api/top-alerts?watch=${watch}`),
  runBotStream: streamBotRun,
  /** The runs going on now, also those a page before this one started. */
  liveRuns: () => request<{ runs: { key: string; bot: string; bot_name: string; task: string; started: number }[] }>('/api/bots/live'),
  followRun,
  /** Ends a live run; its stream then closes with an error event (status 499). */
  botRuns: () => request<{ runs: SavedRun[] }>('/api/bots/runs'),
  botRun: (id: string) => request<SavedAnswer>(`/api/bots/runs/${encodeURIComponent(id)}`),
  stopBotRun: (runId: string) => post<{ ok: boolean }>(`/api/bots/runs/${encodeURIComponent(runId)}/stop`, {}),
  runBot: (id: string, task: string) => post<BotRun>(`/api/bots/${encodeURIComponent(id)}/run`, { task }),
  usage: () => request<Usage>('/api/usage'),
  agentMap: () => request<AgentMap>('/api/agent-map'), // ~210 KB, rebuilt per call: fetch once per Desk visit
  movers: (limit = 20) => request<Movers>(`/api/movers?limit=${limit}`),
  news: (group: NewsGroup, limit = 80) => request<NewsFeed>(`/api/news/${group}?limit=${limit}`),
  breaking: () => request<BreakingNews>('/api/news/breaking'),
  voice: () => request<VoiceStatus>('/api/voice'),
  voiceSetup: () => post<VoiceStatus>('/api/voice/setup', {}),
  /** `live`: a quick reading of a piece while the person still talks; `parts`: each sentence with the second it ends. `near`: tickers on screen. */
  voiceText: (pcm: ArrayBuffer, near: string, live = false) => request<{ text: string; parts?: [string, number][] }>(`/api/voice?near=${encodeURIComponent(near)}${live ? '&live=1' : ''}`, { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: pcm }),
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
  screener: (group: ScreenerGroup) => request<ScreenTable>(`/api/screener?group=${group}`),
  scanStart: (market: ScreenerGroup, kind: ScanKind) =>
    post<{ job_id: string }>('/api/screener/scan', { market, kind }),
  scanGet: (id: string) => request<ScanJob>(`/api/screener/scan/${id}`),
  cryptoMovers: () => request<Movers>('/api/screener/movers'),
  scanLatest: (market: ScreenerGroup, kind: ScanKind) =>
    request<ScanJob | null>(`/api/screener/scan?market=${market}&kind=${kind}`),
  scanToday: (market: ScreenerGroup, kind: ScanKind, daysAgo = 0) =>
    request<ScanToday>(`/api/screener/today?market=${market}&kind=${kind}&days_ago=${daysAgo}`),
  watch: () => request<WatchFeed>('/api/watch'),
  watchSettings: (patch: Partial<WatchSettings>) => request<WatchSettings>('/api/watch/settings', {
    method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(patch),
  }),
  watchRead: (ids?: string[]) => post<{ marked: number }>('/api/watch/read', { ids: ids ?? null }),
  watchClear: () => request<{ cleared: boolean }>('/api/watch', { method: 'DELETE' }),
  snapshot: (symbol: string) => request<Snapshot>(`/api/snapshot?symbol=${encodeURIComponent(symbol)}`),
  briefCall: () => request<BriefCall>('/api/brief/call'),
  commodityPicks: () => request<CommodityPicks>('/api/commodity-picks'),
  horizons: (group: HorizonGroup) => request<HorizonsAnswer>(`/api/horizons?group=${group}`),
  /** `date`: a saved Friday, 'sofar' for the running week, or nothing for the last finished week. */
  worldWeek: (date?: string, refresh = false) =>
    request<WorldWeek>(`/api/brief/week?${date === 'sofar' ? 'sofar=1&' : date ? `date=${date}&` : ''}${refresh ? 'refresh=1' : ''}`),
  /** Starts the World Desk when the newest finished week has no thesis. `retry`: also after a run that failed; `again`: also over the desk's own thesis. */
  weekThesis: (how?: 'retry' | 'again') => post<ThesisState>(`/api/brief/week/thesis${how ? `?${how}=1` : ''}`, {}),
  briefSimulation: (days = 21) => request<BriefSimulation>(`/api/brief/simulation?days=${days}`),
  brief: (date?: string, refresh = false) =>
    request<Brief>(`/api/brief?${date ? `date=${date}&` : ''}${refresh ? 'refresh=1' : ''}`),
  stockAnalysis: (symbol: string, refresh = false) =>
    request<StockAnalysis>(`/api/stock/analysis?symbol=${encodeURIComponent(symbol)}${refresh ? '&refresh=1' : ''}`,
      { signal: AbortSignal.timeout(STOCK_WAIT_S * 1000) }),
  stockList: () => request<{ stocks: { ticker: string; name: string }[] }>('/api/stock/list'),
  coinAnalysis: (symbol: string, refresh = false) =>
    request<CoinAnalysis>(`/api/coin/analysis?symbol=${encodeURIComponent(symbol)}${refresh ? '&refresh=1' : ''}`,
      { signal: AbortSignal.timeout(STOCK_WAIT_S * 1000) }),
  avgdown: (symbol: string, a: AvgDownAsk) => {
    const p = new URLSearchParams({ symbol, avg: String(a.avg), [a.unit]: String(a.size) })
    if (a.cancel != null) p.set('cancel', String(a.cancel))
    if (a.equity != null) p.set('equity', String(a.equity))
    a.stages.forEach((s) => p.append('stages', s))
    a.targets.forEach((x) => p.append('targets', String(x)))
    return request<AvgDown>(`/api/avgdown?${p}`, { signal: AbortSignal.timeout(STOCK_WAIT_S * 1000) })
  },
  researchPack: (symbol: string, refresh = false) =>
    request<ResearchPack>(`/api/research/pack?symbol=${encodeURIComponent(symbol)}${refresh ? '&refresh=1' : ''}`),
}

// ── useQuery: a small stale-while-revalidate cache ───────────────────────────
// Switching back to a symbol shows the cached data at once, then refreshes it.
const cache = new Map<string, unknown>()
const inflight = new Map<string, { answer: Promise<unknown>; drop: AbortController }>()

// Answers on screen that came from disk (lib/keep.ts) and are not refreshed yet: the top bar says so, with the oldest time.
const old = new Map<string, number>()
const oldWatchers = new Set<() => void>()
let oldest: number | null = null
function markOld(key: string, at?: number) {
  if (at === undefined ? !old.delete(key) : !old.set(key, at)) return
  oldest = old.size ? Math.min(...old.values()) : null
  oldWatchers.forEach((f) => f())
}
/** When the oldest saved answer on screen was fetched, or null when everything shown is fresh. */
export const useSavedSince = () => useSyncExternalStore((f) => { oldWatchers.add(f); return () => oldWatchers.delete(f) }, () => oldest)

/** Fetch once and share the promise, so a prefetch and a render never double up. `fresh` drops the request under way and asks
 *  again: after a change, an answer that started before it would bring the old state back. */
export function fetchCached<T>(key: string, fn: () => Promise<T>, fresh = false): Promise<T> {
  const running = inflight.get(key)
  if (running && !fresh) return running.answer as Promise<T>
  running?.drop.abort()
  const drop = new AbortController()
  dropped = drop.signal
  let asked: Promise<T>
  try { asked = fn() } finally { dropped = null }
  const answer = asked
    .then((v) => { if (inflight.get(key) === mine) { cache.set(key, v); markOld(key); void keep(key, v) } return v })
    .finally(() => { if (inflight.get(key) === mine) inflight.delete(key) })
  const mine = { answer, drop }
  inflight.set(key, mine)
  return answer
}

// How many mounted queries show a key. A request whose screens are all gone is dropped, or a few slow ones would hold the
// browser's six connections and keep the next screen waiting.
const users = new Map<string, number>()
function use(key: string) {
  users.set(key, (users.get(key) ?? 0) + 1)
  return () => {
    users.set(key, users.get(key)! - 1)
    setTimeout(() => { // a screen that shows the same key may be opening right now
      if (users.get(key)) return
      users.delete(key)
      inflight.get(key)?.drop.abort()
    }, 500)
  }
}

/** Puts an answer we already hold (a PUT or POST result) in the cache, so the screen shows it without another GET. */
export function setCached<T>(key: string, value: T) { cache.set(key, value) }
export const getCached = <T>(key: string) => cache.get(key) as T | undefined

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
  const asked = useRef(0)

  if (state.current.key !== key) state.current = { key, loading: key !== null }

  const load = useRef((k: string, fresh = false) => {
    state.current.loading = true
    asked.current = Date.now()
    // a newer request may take this one's place: its answer counts here too
    const newest = (p: Promise<unknown>): Promise<unknown> => p.catch((e) => {
      const next = e instanceof ApiError && e.status === DROPPED ? inflight.get(k) : undefined
      if (next) return newest(next.answer)
      throw e
    })
    newest(fetchCached(k, () => fnRef.current(), fresh))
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
    let here = true
    if (!cache.has(key)) void recall(key).then((row) => {
      if (!row || !here || cache.has(key)) return // the fresh answer won the race, or the screen moved on
      cache.set(key, row.value)
      markOld(key, row.at)
      bump((n) => n + 1)
    })
    const leave = use(key)
    load(key)
    const poll = () => { if (refreshMs && !document.hidden && Date.now() - asked.current >= refreshMs * 0.9) load(key) }
    const id = refreshMs ? setInterval(poll, refreshMs) : undefined
    document.addEventListener('visibilitychange', poll) // back after a while: the prices on screen are old, so ask at once
    return () => { here = false; clearInterval(id); document.removeEventListener('visibilitychange', poll); markOld(key); leave() }
  }, [key, refreshMs, load])

  return {
    data: key === null ? undefined : (cache.get(key) as T | undefined),
    error: state.current.error,
    loading: state.current.loading,
    // redraw at the start too: a Try again or Refresh click shows its loading state at once, not when the answer lands
    refresh: () => { if (key !== null) { load(key, true); bump((n) => n + 1) } },
  }
}
