// Quant > Models > Order flow: the pure part. Binance's free market-data websockets give the top 20 levels of the book
// (a full snapshot every 100 ms) and the aggregated trades. Nothing here touches the network or the page, so every rule
// below is tested in ui/tests/orderbook.test.ts.
//
// There are no order ids on a free feed: a "book change" is inferred by comparing two snapshots against the trades that
// arrived between them. Level 3 (every order with its id) exists only on paid feeds (Nasdaq TotalView, CME).

export type Venue = 'spot' | 'perp'
export type Side = 'bid' | 'ask'
export interface Level { p: number; q: number }
/** Top of the book at one moment. `t` is when we received it (the spot feed has no event time), bids best first. */
export interface Book { t: number; bids: Level[]; asks: Level[] }
/** One aggregated trade. `sell`: the buyer was the resting order, so the aggressor sold and the trade hit a bid. */
export interface Trade { t: number; rt: number; p: number; q: number; sell: boolean }
export type ChangeKind = 'add' | 'cancel' | 'fill'
export interface BookChange { t: number; side: Side; p: number; q: number; kind: ChangeKind }
export interface Column { i: number; bids: Level[]; asks: Level[]; px: number | null }

const EPS = 1e-9

// ── streams ─────────────────────────────────────────────────────────────────────────────────────

const HOSTS = { spot: 'wss://stream.binance.com:9443', perpPublic: 'wss://fstream.binance.com/public', perpMarket: 'wss://fstream.binance.com/market' } as const

/** The websockets to open for a symbol: spot is one combined stream; USDT-M futures split depth (`/public`) from trades
 *  (`/market`), measured 2026-12-05. Null for anything that is not a plain Binance symbol. */
export function streamUrls(symbol: string, venue: Venue): string[] | null {
  const s = symbol.trim().toLowerCase()
  if (!/^[a-z0-9]{3,20}$/.test(s)) return null
  const depth = `${s}@depth20@100ms`, trades = `${s}@aggTrade`
  return venue === 'spot'
    ? [`${HOSTS.spot}/stream?streams=${depth}/${trades}`]
    : [`${HOSTS.perpPublic}/stream?streams=${depth}`, `${HOSTS.perpMarket}/stream?streams=${trades}`]
}

function levels(raw: unknown, desc: boolean): Level[] {
  if (!Array.isArray(raw)) return []
  const out: Level[] = []
  for (const r of raw) {
    const p = Number(r?.[0]), q = Number(r?.[1])
    if (Number.isFinite(p) && Number.isFinite(q) && q > 0) out.push({ p, q })
  }
  return out.sort((a, b) => (desc ? b.p - a.p : a.p - b.p))
}

export type Parsed = { kind: 'book'; book: Book } | { kind: 'trade'; trade: Trade }

/** One combined-stream message to a book snapshot or a trade; anything else (acks, junk) is null. Spot depth is
 *  {bids, asks}, futures depth is {b, a}; both are the top 20 each side, whole, not a delta (measured 2026-12-05). */
export function parseMessage(raw: string, now: number): Parsed | null {
  let m: { stream?: unknown; data?: Record<string, unknown> }
  try { m = JSON.parse(raw) } catch { return null }
  const d = m?.data
  if (typeof m?.stream !== 'string' || !d) return null
  if (m.stream.endsWith('@aggTrade')) {
    const p = Number(d.p), q = Number(d.q), t = Number(d.T)
    if (!Number.isFinite(p) || !Number.isFinite(q) || !Number.isFinite(t) || typeof d.m !== 'boolean') return null
    return { kind: 'trade', trade: { t, rt: now, p, q, sell: d.m } }
  }
  if (m.stream.includes('@depth')) {
    const bids = levels(d.bids ?? d.b, true), asks = levels(d.asks ?? d.a, false)
    return bids.length && asks.length ? { kind: 'book', book: { t: now, bids, asks } } : null
  }
  return null
}

// ── book arithmetic ─────────────────────────────────────────────────────────────────────────────

/** Share of the top `n` levels' size that is on the bid side, scaled to -1 (all asks) .. +1 (all bids). By size, not value. */
export function imbalance(book: Pick<Book, 'bids' | 'asks'>, n = 10): number {
  const sum = (ls: Level[]) => ls.slice(0, n).reduce((a, l) => a + l.q, 0)
  const b = sum(book.bids), a = sum(book.asks)
  return b + a > 0 ? (b - a) / (b + a) : 0
}

export const spreadOf = (book: Pick<Book, 'bids' | 'asks'>) => book.asks[0].p - book.bids[0].p
export const midOf = (book: Pick<Book, 'bids' | 'asks'>) => (book.asks[0].p + book.bids[0].p) / 2
/** Spread as basis points of the mid. */
export const spreadBps = (book: Pick<Book, 'bids' | 'asks'>) => (spreadOf(book) / midOf(book)) * 1e4

/**
 * What changed between two snapshots, one entry per level and kind.
 *  - only levels both snapshots can see are compared: a level that slid into or out of the top 20 is not an add or a cancel;
 *  - a sell trade at a bid's price (a buy trade at an ask's) is a fill, up to the size that was resting there;
 *  - size added on top of a fill is an add; size that left beyond the fills is a cancel.
 * `trades` are the trades that arrived after `prev` and up to `next`.
 */
export function diffBooks(prev: Book, next: Book, trades: Trade[]): BookChange[] {
  const out: BookChange[] = []
  const side = (ps: Level[], ns: Level[], s: Side) => {
    if (!ps.length || !ns.length) return
    // the deepest price both snapshots show; beyond it one of them has no information
    const edge = s === 'bid' ? Math.max(ps[ps.length - 1].p, ns[ns.length - 1].p) : Math.min(ps[ps.length - 1].p, ns[ns.length - 1].p)
    const inside = (p: number) => (s === 'bid' ? p >= edge - EPS : p <= edge + EPS)
    const was = new Map<number, number>(), now = new Map<number, number>()
    for (const l of ps) if (inside(l.p)) was.set(l.p, l.q)
    for (const l of ns) if (inside(l.p)) now.set(l.p, l.q)
    const traded = new Map<number, number>()
    for (const t of trades) if (t.sell === (s === 'bid')) traded.set(t.p, (traded.get(t.p) ?? 0) + t.q)
    const prices = [...new Set([...was.keys(), ...now.keys()])].sort((a, b) => (s === 'bid' ? b - a : a - b))
    for (const p of prices) {
      const q0 = was.get(p) ?? 0, q1 = now.get(p) ?? 0
      const fill = Math.min(traded.get(p) ?? 0, q0)
      const rest = q1 - q0 + fill // the change that is not a fill
      if (fill > EPS) out.push({ t: next.t, side: s, p, q: fill, kind: 'fill' })
      if (rest > EPS) out.push({ t: next.t, side: s, p, q: rest, kind: 'add' })
      else if (rest < -EPS) out.push({ t: next.t, side: s, p, q: -rest, kind: 'cancel' })
    }
  }
  side(prev.bids, next.bids, 'bid')
  side(prev.asks, next.asks, 'ask')
  return out
}

// ── bounded memory ──────────────────────────────────────────────────────────────────────────────

/** A fixed-size window of the newest items: pushing past the capacity drops the oldest. */
export class RingBuffer<T> {
  readonly capacity: number
  private items: (T | undefined)[]
  private head = 0
  private n = 0
  constructor(capacity: number) { this.capacity = capacity; this.items = new Array(capacity) }
  get length() { return this.n }
  push(v: T) {
    this.items[(this.head + this.n) % this.capacity] = v
    if (this.n < this.capacity) this.n++
    else this.head = (this.head + 1) % this.capacity
  }
  /** Oldest first. */
  toArray(): T[] { return Array.from({ length: this.n }, (_, i) => this.items[(this.head + i) % this.capacity] as T) }
  /** The newest `k` items, newest first. */
  latest(k: number): T[] {
    const out: T[] = []
    for (let i = this.n - 1; i >= 0 && out.length < k; i--) out.push(this.items[(this.head + i) % this.capacity] as T)
    return out
  }
  last(): T | undefined { return this.n ? (this.items[(this.head + this.n - 1) % this.capacity] as T) : undefined }
  replaceLast(v: T) { if (this.n) this.items[(this.head + this.n - 1) % this.capacity] = v }
  clear() { this.items = new Array(this.capacity); this.head = 0; this.n = 0 }
}

export const COL_MS = 250
/** Four minutes of 250 ms columns. */
export const MAX_COLS = 960

/** Everything the page shows, in ring buffers: the book, the trade tape, the inferred book changes and the heat-map columns. */
export class FlowStore {
  book: Book | null = null
  trades = new RingBuffer<Trade>(2000)
  changes = new RingBuffer<BookChange>(24_000) // a full minute: 600 snapshots of 40 levels (400 held 6 s of BTC)
  cols = new RingBuffer<Column>(MAX_COLS)
  private pending: Trade[] = []

  onTrade(t: Trade) {
    this.trades.push(t)
    this.pending.push(t)
    if (this.pending.length > 500) this.pending.shift()
    const c = this.cols.last()
    if (c) c.px = t.p
  }

  onBook(book: Book) {
    if (this.book) for (const c of diffBooks(this.book, book, this.pending)) this.changes.push(c)
    this.pending = []
    this.book = book
    const i = Math.floor(book.t / COL_MS), last = this.cols.last()
    const px = this.trades.last()?.p ?? null
    if (last && last.i === i) { this.cols.replaceLast({ i, bids: book.bids, asks: book.asks, px: last.px ?? px }); return }
    if (last && i - last.i > MAX_COLS) this.cols.clear() // a long gap: do not stretch the old picture across it
    // the feed sends nothing while the book is still: carry the last snapshot over the quiet columns
    const from = this.cols.last() ? this.cols.last()!.i + 1 : i
    for (let k = from; k < i; k++) this.cols.push({ i: k, bids: this.cols.last()!.bids, asks: this.cols.last()!.asks, px: this.cols.last()!.px })
    this.cols.push({ i, bids: book.bids, asks: book.asks, px })
  }

  /** Buy and sell volume of the trades in the `ms` before `now`. */
  volume(ms: number, now: number): { buy: number; sell: number } {
    let buy = 0, sell = 0
    for (const t of this.trades.latest(this.trades.capacity)) {
      if (t.rt < now - ms) break
      if (t.sell) sell += t.q; else buy += t.q
    }
    return { buy, sell }
  }

  /** Adds, cancels and fills (size) in the `ms` before `now`. */
  actions(ms: number, now: number): Record<ChangeKind, number> {
    const out = { add: 0, cancel: 0, fill: 0 }
    for (const c of this.changes.latest(this.changes.capacity)) {
      if (c.t < now - ms) break
      out[c.kind] += c.q
    }
    return out
  }

  /** The feed dropped: what we hold no longer connects to what comes next, so the next snapshot starts a fresh picture. */
  gap() { this.book = null; this.pending = []; this.cols.clear() }

  clear() { this.gap(); this.trades.clear(); this.changes.clear() }
}

// ── the heat map's grid ─────────────────────────────────────────────────────────────────────────

export interface Heat {
  /** resting size per cell, columns oldest to newest, rows from the low price up */
  cells: Float32Array
  cols: number
  rows: number
  lo: number
  hi: number
  /** where the colour scale tops out: the 97th percentile of the non-empty cells, so one wall does not wash out the rest */
  vmax: number
  /** per column: the last trade price, else the mid */
  path: (number | null)[]
  /** the time of the grid's left edge in store columns (a column is COL_MS long), and how many store columns make one grid column */
  t0: number
  step: number
}

/**
 * The visible part of the store as a grid. Each output column is the last `step` store columns (step 4 turns 250 ms into 1 s).
 * The price range is the path of the price plus half the typical depth span either side, so the picture is not stretched by
 * one thin moment.
 */
export function heatGrid(cols: Column[], rows: number, step = 1): Heat | null {
  if (!cols.length) return null
  const picked: Column[] = []
  for (let e = cols.length - 1; e >= 0; e -= step) picked.unshift(cols[e])
  const mids = picked.map((c) => (c.bids[0].p + c.asks[0].p) / 2)
  const spans = picked.map((c) => c.asks[c.asks.length - 1].p - c.bids[c.bids.length - 1].p).sort((a, b) => a - b)
  const span = spans[Math.floor(spans.length / 2)]
  const path = picked.map((c, i) => c.px ?? mids[i])
  const lo = Math.min(...path, ...mids) - span / 2, hi = Math.max(...path, ...mids) + span / 2
  const h = (hi - lo) / rows || 1
  const cells = new Float32Array(picked.length * rows)
  picked.forEach((c, x) => {
    for (const l of [...c.bids, ...c.asks]) {
      if (l.p < lo - EPS || l.p > hi + EPS) continue
      cells[x * rows + Math.min(rows - 1, Math.max(0, Math.floor((l.p - lo) / h)))] += l.q
    }
  })
  const filled = Array.from(cells).filter((v) => v > 0).sort((a, b) => a - b)
  const vmax = filled.length ? filled[Math.min(filled.length - 1, Math.floor(filled.length * 0.97))] : 1
  return { cells, cols: picked.length, rows, lo, hi, vmax, path, t0: picked[0].i - (step - 1), step }
}
