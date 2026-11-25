// GET /api/heatmap?market=us|idx|crypto. Typed here, in the heatmap's own files, per the build brief.
import { ApiError, type Market } from '../api'

export interface HeatItem {
  symbol: string // TradingView style: NASDAQ:AAPL, IDX:BBRI, BINANCE:BTCUSDT
  ticker: string
  name: string
  size: number // market cap, or 24h volume when size_by is "volume"
  change_pct: number | null
  last: number | null
}
export interface HeatGroup { name: string; items: HeatItem[] }
export interface Heatmap {
  market: Market
  as_of: string // UTC ISO
  source: string // plain words
  size_by: 'market_cap' | 'volume' | 'equal'
  currency: string
  groups: HeatGroup[]
  missing: string[]
  note: string | null
  refreshing: boolean // the route returned the previous map and is rebuilding it
}

/** Trust boundary: the shape the screen relies on, checked once. Anything else is an error, not a guess. */
function parse(body: unknown, market: Market): Heatmap {
  const b = body as Partial<Heatmap> | null
  const ok = b && typeof b === 'object' && Array.isArray(b.groups) && typeof b.as_of === 'string'
    && (b.size_by === 'market_cap' || b.size_by === 'volume' || b.size_by === 'equal')
    && b.groups.every((g) => g && typeof g.name === 'string' && Array.isArray(g.items))
  if (!ok) throw new ApiError('The heatmap answer was not in the expected shape.', 0)
  return {
    market,
    as_of: b.as_of!,
    source: typeof b.source === 'string' ? b.source : '',
    size_by: b.size_by!,
    currency: typeof b.currency === 'string' ? b.currency : '',
    groups: b.groups!,
    missing: Array.isArray(b.missing) ? b.missing : [],
    note: typeof b.note === 'string' && b.note ? b.note : null,
    refreshing: b.refreshing === true,
  }
}

export async function fetchHeatmap(market: Market): Promise<Heatmap> {
  let res: Response
  try {
    res = await fetch(`/api/heatmap?market=${encodeURIComponent(market)}`)
  } catch {
    throw new ApiError('The backend is not answering. Start it with `make api`, or reopen the app.', 0)
  }
  if (!res.ok) {
    const body = await res.json().catch(() => null)
    throw new ApiError(typeof body?.detail === 'string' ? body.detail : `Request failed (${res.status}).`, res.status)
  }
  return parse(await res.json(), market)
}

// ── remembered choices ───────────────────────────────────────────────────────────────────────────
export interface Prefs { market: Market; grouped: boolean }
const KEY = 'terminal.heatmap.v1'
const DEFAULTS: Prefs = { market: 'us', grouped: true }

export function loadPrefs(): Prefs {
  try {
    const p = JSON.parse(localStorage.getItem(KEY) ?? 'null')
    return {
      market: ['us', 'idx', 'crypto', 'forex', 'commodity'].includes(p?.market) ? p.market : DEFAULTS.market,
      grouped: typeof p?.grouped === 'boolean' ? p.grouped : DEFAULTS.grouped,
    }
  } catch {
    return DEFAULTS // blocked storage or a bad value: run without memory
  }
}

export function savePrefs(p: Prefs) {
  try { localStorage.setItem(KEY, JSON.stringify(p)) } catch { /* storage unavailable: the choice holds for this session */ }
}
