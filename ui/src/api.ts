// Typed client for the routes in docs/api.md. Every screen reads data through here.
import { useEffect, useRef, useState } from 'react'
import type { LiveEvent } from './desk/live'

export type Market = 'idx' | 'us' | 'crypto'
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
export interface Quote {
  symbol: string
  last: number | null
  prev_close: number | null
  change: number | null
  change_pct: number | null
  t: number | null
  error: string | null
}
export interface TvShape { id: string; tool: string; points: { t: number; price: number; interval?: string; offset?: number }[]; props: Record<string, unknown> }
export interface TvDrawings { symbol: string; pulledAt: string | null; mintick: number | null; shapes: TvShape[] }
export interface Spark { symbol: string; points: number[]; prev_close: number | null; error: string | null }
export interface Strategy {
  path: string; name: string; market: Market; symbols: string[]; timeframe: string; status: string
}
export interface Gate { threshold: number | boolean | null; value: number | null; pass: boolean }
export type Stats = Record<string, number | null | Record<string, number>>
export interface BacktestSummary {
  id: string; name: string; spec: string; symbol: string; tf: string; period: string
  verdict: Verdict; gates_passed: number; gates_total: number; ran_at: number; synthetic: boolean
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
}
/** GET /api/backtests/{id}/monte-carlo. All figures are % change of equity. `runs` is 0 when there are under 2 trades. */
export interface MonteCarlo {
  scope: 'oos' | 'all'; trades: number; runs: number; seed?: number; risk_pct?: number
  risk_from: string | null; synthetic: boolean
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
export interface Bot { id: string; name: string; role: string; subagents: { name: string; description: string }[] }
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
export type NewsGroup = 'us' | 'idx' | 'crypto'
// GET /api/agent-files: a file behind the workflow map, with the hash a save must match
export interface AgentFile { path: string; text: string; hash: string }
export interface NewsItem { id: string; title: string; url: string; source: string; published: number | null; summary: string; tags: string[] }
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
  quotes: (symbols: string[]) =>
    request<{ quotes: Quote[] }>(`/api/quotes?symbols=${encodeURIComponent(symbols.join(','))}`),
  tvDrawings: (symbol: string) => request<TvDrawings>(`/api/tv-drawings?symbol=${encodeURIComponent(symbol)}`),
  sparklines: (symbols: string[]) =>
    request<{ sparks: Spark[] }>(`/api/sparklines?symbols=${encodeURIComponent(symbols.join(','))}`),
  strategies: () => request<{ strategies: Strategy[] }>('/api/strategies'),
  backtests: () => request<{ backtests: BacktestSummary[] }>('/api/backtests'),
  backtest: (id: string) => request<Backtest>(`/api/backtests/${encodeURIComponent(id)}`),
  monteCarlo: (id: string, scope: 'oos' | 'all') =>
    request<MonteCarlo>(`/api/backtests/${encodeURIComponent(id)}/monte-carlo?scope=${scope}`),
  runBacktest: (body: { spec: string; symbol?: string | null; tf?: string | null; start?: string | null; oos?: number }) =>
    post<Backtest>('/api/backtests', body),
  plan: (body: PlanRequest) => post<Plan>('/api/plan', body),
  bots: () => request<{ bots: Bot[] }>('/api/bots'),
  runBotStream: streamBotRun,
  runBot: (id: string, task: string) => post<BotRun>(`/api/bots/${encodeURIComponent(id)}/run`, { task }),
  usage: () => request<Usage>('/api/usage'),
  agentMap: () => request<AgentMap>('/api/agent-map'), // ~210 KB, rebuilt per call: fetch once per Desk visit
  movers: (limit = 20) => request<Movers>(`/api/movers?limit=${limit}`),
  news: (group: NewsGroup, limit = 80) => request<NewsFeed>(`/api/news/${group}?limit=${limit}`),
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
