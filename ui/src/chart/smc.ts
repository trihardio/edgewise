// Smart Money Concepts overlay: BOS / CHoCH (internal + swing), order blocks, equal highs / lows, fair value gaps,
// swing points, premium / discount zones and the strong / weak high and low.
//
// Credit: the rules follow LuxAlgo's open-source "Smart Money Concepts (SMC) [LuxAlgo]" TradingView indicator
// (https://www.tradingview.com/script/CnB3fSph-Smart-Money-Concepts-SMC-LuxAlgo/), © LuxAlgo, licensed under
// Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0, https://creativecommons.org/licenses/by-nc-sa/4.0/).
// This file is a derivative work (an independent TypeScript re-implementation of those rules, no Pine code is
// included) and is shared under the same CC BY-NC-SA 4.0 licence, for Rassam's personal, non-commercial use.
// Source: LuxAlgo Library — luxalgo.com/library/indicator/smart-money-concepts-smc/
//
// No lookahead: every item carries `confirmIndex`, the bar on whose close it became known (a pivot of size n is known
// n bars after it), and nothing in the result depends on bars after that index except `mitigatedIndex` / `filledIndex`.
// Left out on purpose: Color Candles, the FVG "Timeframe" (chart timeframe only) and the daily/weekly/monthly highs/lows.
import type {
  IChartApi, IPrimitivePaneRenderer, IPrimitivePaneView, ISeriesApi, ISeriesPrimitive, Logical, SeriesAttachedParameter,
  SeriesType, Time,
} from 'lightweight-charts'
import type { Candle } from '../api'
import { xOfLogical } from './geometry.ts' // with their extensions so `node --test` (tests/smc.test.ts) can load them
import { fitX } from './labelfit.ts'

export type SmcMode = 'Historical' | 'Present'
export type SmcStyle = 'Colored' | 'Monochrome'
export type SmcShow = 'All' | 'BOS' | 'CHoCH'
export type SmcSize = 'tiny' | 'small' | 'normal'
export type SmcObFilter = 'Atr' | 'Cumulative Mean Range'
export type SmcMitigation = 'Close' | 'High/Low'
export type SmcScope = 'internal' | 'swing'
export type SmcDir = 'bull' | 'bear'

export interface SmcOpts {
  on: boolean
  mode: SmcMode                // Historical: every item; Present: only the latest structure / swing point / EQH / EQL
  style: SmcStyle              // Monochrome draws structure in grey
  internal: boolean            // real-time internal structure (pivot size 5)
  internalBull: SmcShow
  internalBear: SmcShow
  confluence: boolean          // drop internal breaks whose bar's wicks disagree with the break
  internalLabel: SmcSize
  swing: boolean               // real-time swing structure (pivot size = swingLength)
  swingBull: SmcShow
  swingBear: SmcShow
  swingLabel: SmcSize
  swingLength: number
  swingPoints: boolean         // HH / LH / HL / LL labels at swing pivots
  strongWeak: boolean          // Strong / Weak High and Low at the right edge
  obInternal: boolean
  obInternalCount: number      // most recent unmitigated internal order blocks shown
  obSwing: boolean
  obSwingCount: number
  obFilter: SmcObFilter        // bars with range >= 2 x ATR(200) (or 2 x mean range) can't be the order block
  obMitigation: SmcMitigation  // what breaks a block: the close, or the wick
  obMitigated: boolean         // also draw broken blocks, ending at the bar that broke them (LuxAlgo deletes them)
  eq: boolean
  eqBars: number               // bars each side that confirm an equal high / low pivot
  eqThreshold: number          // x ATR(200): how close two pivots must be to count as equal
  eqLabel: SmcSize
  fvg: boolean
  fvgAuto: boolean             // ignore gaps whose middle bar moved less than 2 x the average bar move
  fvgExtend: number            // bars the gap box reaches past its bar
  zones: boolean               // premium / equilibrium / discount of the current swing range
}

// Rassam's TradingView settings (BTCUSDT 1D, 2026-11-27): "Historical Colored All All tiny All All small 50 5 5 Atr
// High/Low 3 0.1 tiny 1". The last 1 is Extend FVG. Toggles his legend can't show are set from what his chart shows
// (swing order blocks, swing points, zones, strong/weak on); FVG stays off, the LuxAlgo default.
// Rassam's inputs, read from his TradingView chart's LuxAlgo study (2026-11-27): swing points, swing order blocks and
// premium / discount zones are off there.
export const SMC_DEFAULTS: SmcOpts = {
  on: false, mode: 'Historical', style: 'Colored',
  internal: true, internalBull: 'All', internalBear: 'All', confluence: false, internalLabel: 'tiny',
  swing: true, swingBull: 'All', swingBear: 'All', swingLabel: 'small', swingLength: 50, swingPoints: false, strongWeak: true,
  obInternal: true, obInternalCount: 5, obSwing: false, obSwingCount: 5, obFilter: 'Atr', obMitigation: 'High/Low', obMitigated: false,
  eq: true, eqBars: 3, eqThreshold: 0.1, eqLabel: 'tiny',
  fvg: false, fvgAuto: true, fvgExtend: 1,
  zones: false,
}
export const SMC_LIMITS = {
  swingLength: [10, 200], obInternalCount: [1, 20], obSwingCount: [1, 20], eqBars: [1, 20], eqThreshold: [0, 0.5], fvgExtend: [0, 50],
} as const

export interface SmcStructure { kind: 'BOS' | 'CHoCH'; scope: SmcScope; dir: SmcDir; fromIndex: number; toIndex: number; price: number; confirmIndex: number }
export interface SmcOrderBlock { scope: SmcScope; dir: SmcDir; fromIndex: number; top: number; bottom: number; confirmIndex: number; mitigatedIndex: number | null }
export interface SmcEqual { kind: 'EQH' | 'EQL'; fromIndex: number; fromPrice: number; toIndex: number; price: number; confirmIndex: number }
export interface SmcFvg { dir: SmcDir; fromIndex: number; toIndex: number; top: number; bottom: number; confirmIndex: number; filledIndex: number | null }
export interface SmcSwingPoint { kind: 'HH' | 'LH' | 'HL' | 'LL'; index: number; price: number; confirmIndex: number }
export interface SmcBand { top: number; bottom: number }
export interface SmcZones { fromIndex: number; toIndex: number; premium: SmcBand; equilibrium: SmcBand; discount: SmcBand; confirmIndex: number }
export interface SmcLevel { index: number; price: number; strong: boolean }
export interface SmcResult {
  structures: SmcStructure[]
  orderBlocks: SmcOrderBlock[]   // every block found, broken or not; `visibleOrderBlocks` picks what LuxAlgo shows
  equal: SmcEqual[]
  fvgs: SmcFvg[]                 // every gap found; LuxAlgo shows only the unfilled ones
  swingPoints: SmcSwingPoint[]
  zones: SmcZones | null         // live drawing: the state at the last bar
  strongWeak: { high: SmcLevel; low: SmcLevel; confirmIndex: number } | null
}

const INTERNAL_SIZE = 5
const ATR_LEN = 200

/** Wilder ATR like Pine's ta.atr: NaN until `len` bars, seeded with the simple mean of the first `len` true ranges. */
function atrOf(c: Candle[], len: number): Float64Array {
  const out = new Float64Array(c.length).fill(NaN)
  let sum = 0, v = NaN
  for (let i = 0; i < c.length; i++) {
    const b = c[i], tr = i === 0 ? b.h - b.l : Math.max(b.h - b.l, Math.abs(b.h - c[i - 1].c), Math.abs(b.l - c[i - 1].c))
    if (i < len) { sum += tr; if (i === len - 1) v = sum / len }
    else v = (v * (len - 1) + tr) / len
    out[i] = v
  }
  return out
}

interface Pivot { price: number; index: number; crossed: boolean }
interface Leg { size: number; leg: number; hi: Pivot | null; lo: Pivot | null; prevHi: number; prevLo: number; trend: number }

/** Pure compute over the whole series. */
export function smc(c: Candle[], o: SmcOpts): SmcResult {
  const N = c.length
  const atr = atrOf(c, ATR_LEN)
  const swing: Leg = { size: Math.max(1, Math.round(o.swingLength)), leg: 0, hi: null, lo: null, prevHi: NaN, prevLo: NaN, trend: 0 }
  const internal: Leg = { size: INTERNAL_SIZE, leg: 0, hi: null, lo: null, prevHi: NaN, prevLo: NaN, trend: 0 }
  const structures: SmcStructure[] = [], obs: SmcOrderBlock[] = [], equal: SmcEqual[] = [], fvgs: SmcFvg[] = [], points: SmcSwingPoint[] = []
  const liveObs: SmcOrderBlock[] = [], liveFvgs: SmcFvg[] = []
  let trailUp = N ? c[0].h : NaN, trailDn = N ? c[0].l : NaN, trailUpX = 0, trailDnX = 0
  let cumRange = 0, cumMove = 0
  let eqTop: { price: number; index: number } | null = null, eqBtm: { price: number; index: number } | null = null
  const eqLen = Math.max(1, Math.round(o.eqBars))
  let eqLeg = 0

  // Order block of a break: the bar with the extreme low (bull) or high (bear) after the pivot and before the break,
  // skipping bars too volatile to be one (range >= 2 x the filter). Ties go to the older bar, as in LuxAlgo.
  const orderBlock = (scope: SmcScope, dir: SmcDir, pivot: number, n: number, cmr: Float64Array) => {
    let best = -1
    for (let i = n - 1; i > pivot; i--) {
      const b = c[i], th = o.obFilter === 'Atr' ? atr[i] : cmr[i]
      if (Number.isFinite(th) && b.h - b.l >= 2 * th) continue // shortcut: no filter before ATR(200) exists, LuxAlgo's newer build behaves alike
      if (best < 0 || (dir === 'bull' ? b.l <= c[best].l : b.h >= c[best].h)) best = i
    }
    if (best < 0) return
    const ob: SmcOrderBlock = { scope, dir, fromIndex: best, top: c[best].h, bottom: c[best].l, confirmIndex: n, mitigatedIndex: null }
    obs.push(ob); liveObs.push(ob)
  }
  const cmr = new Float64Array(N) // cumulative mean range, Pine ta.cum(high - low) / bar_index (NaN on bar 0)
  for (let i = 0; i < N; i++) { cumRange += c[i].h - c[i].l; cmr[i] = i ? cumRange / i : NaN }

  for (let n = 0; n < N; n++) {
    const b = c[n]
    // 1. Pivots: bar n-size starts a new leg when it out-reaches the `size` bars after it.
    for (const s of [swing, internal]) {
      if (n < s.size) continue
      const p = n - s.size
      let hi = -Infinity, lo = Infinity
      for (let i = p + 1; i <= n; i++) { if (c[i].h > hi) hi = c[i].h; if (c[i].l < lo) lo = c[i].l }
      const leg = c[p].h > hi ? 0 : c[p].l < lo ? 1 : s.leg
      if (leg === 0 && s.leg !== 0) { // swing high at p
        if (s === swing) {
          points.push({ kind: s.hi && c[p].h <= s.hi.price ? 'LH' : 'HH', index: p, price: c[p].h, confirmIndex: n })
          trailUp = c[p].h; trailUpX = p
        }
        s.hi = { price: c[p].h, index: p, crossed: false }
      } else if (leg === 1 && s.leg !== 1) { // swing low at p
        if (s === swing) {
          points.push({ kind: s.lo && c[p].l < s.lo.price ? 'LL' : 'HL', index: p, price: c[p].l, confirmIndex: n })
          trailDn = c[p].l; trailDnX = p
        }
        s.lo = { price: c[p].l, index: p, crossed: false }
      }
      s.leg = leg
    }
    if (b.h >= trailUp) { trailUp = b.h; trailUpX = n }
    if (b.l <= trailDn) { trailDn = b.l; trailDnX = n }

    // 2. Breaks: the close crosses the last pivot. With the trend = BOS, against it = CHoCH.
    if (n > 0) {
      const upper = b.h - Math.max(b.c, b.o), lower = Math.min(b.c, b.o) - b.l
      for (const s of [internal, swing]) {
        const scope: SmcScope = s === swing ? 'swing' : 'internal'
        const h = s.hi, l = s.lo
        if (h && !h.crossed && b.c > h.price && c[n - 1].c <= (Number.isNaN(s.prevHi) ? h.price : s.prevHi)
          && (s === swing || ((!swing.hi || h.price !== swing.hi.price) && (!o.confluence || upper > lower)))) {
          structures.push({ kind: s.trend < 0 ? 'CHoCH' : 'BOS', scope, dir: 'bull', fromIndex: h.index, toIndex: n, price: h.price, confirmIndex: n })
          h.crossed = true; s.trend = 1
          if (scope === 'internal' ? o.obInternal : o.obSwing) orderBlock(scope, 'bull', h.index, n, cmr)
        }
        if (l && !l.crossed && b.c < l.price && c[n - 1].c >= (Number.isNaN(s.prevLo) ? l.price : s.prevLo)
          && (s === swing || ((!swing.lo || l.price !== swing.lo.price) && (!o.confluence || upper < lower)))) {
          structures.push({ kind: s.trend > 0 ? 'CHoCH' : 'BOS', scope, dir: 'bear', fromIndex: l.index, toIndex: n, price: l.price, confirmIndex: n })
          l.crossed = true; s.trend = -1
          if (scope === 'internal' ? o.obInternal : o.obSwing) orderBlock(scope, 'bear', l.index, n, cmr)
        }
      }
    }
    for (const s of [swing, internal]) { s.prevHi = s.hi ? s.hi.price : NaN; s.prevLo = s.lo ? s.lo.price : NaN }

    // 3. Mitigation of blocks made on earlier bars.
    for (let k = liveObs.length - 1; k >= 0; k--) {
      const ob = liveObs[k]
      if (ob.confirmIndex >= n) continue
      const hit = ob.dir === 'bull' ? (o.obMitigation === 'Close' ? b.c : b.l) < ob.bottom : (o.obMitigation === 'Close' ? b.c : b.h) > ob.top
      if (hit) { ob.mitigatedIndex = n; liveObs.splice(k, 1) }
    }

    // 4. Equal highs / lows, LuxAlgo's 2024 build: the same leg logic as the structure pivots with size = Bars
    //    Confirmation; a new leg's pivot within eqThreshold x ATR(200) of the previous pivot on its side is equal.
    //    Checked against LuxAlgo's labels on BYBIT:ETHUSDT.P 1D (2026-11-27).
    if (o.eq && n >= eqLen) {
      const p = n - eqLen
      let hi = -Infinity, lo = Infinity
      for (let i = p + 1; i <= n; i++) { if (c[i].h > hi) hi = c[i].h; if (c[i].l < lo) lo = c[i].l }
      const leg = c[p].h > hi ? 0 : c[p].l < lo ? 1 : eqLeg
      const tol = atr[n] * o.eqThreshold // NaN before ATR(200): no EQH / EQL, as in Pine
      if (leg === 0 && eqLeg !== 0) {
        if (eqTop && Math.abs(c[p].h - eqTop.price) < tol) equal.push({ kind: 'EQH', fromIndex: eqTop.index, fromPrice: eqTop.price, toIndex: p, price: c[p].h, confirmIndex: n })
        eqTop = { price: c[p].h, index: p }
      } else if (leg === 1 && eqLeg !== 1) {
        if (eqBtm && Math.abs(c[p].l - eqBtm.price) < tol) equal.push({ kind: 'EQL', fromIndex: eqBtm.index, fromPrice: eqBtm.price, toIndex: p, price: c[p].l, confirmIndex: n })
        eqBtm = { price: c[p].l, index: p }
      }
      eqLeg = leg
    }

    // 5. Fair value gaps: bar n leaves a gap to bar n-2, the middle bar closed beyond it and moved more than the threshold.
    const move = n > 0 ? (c[n - 1].c - c[n - 1].o) / c[n - 1].o * 100 : 0
    cumMove += Math.abs(move)
    for (let k = liveFvgs.length - 1; k >= 0; k--) {
      const g = liveFvgs[k]
      if (g.dir === 'bull' ? b.l < g.bottom : b.h > g.top) { g.filledIndex = n; liveFvgs.splice(k, 1) }
    }
    if (o.fvg && n >= 2) {
      const th = o.fvgAuto ? 2 * cumMove / n : 0, a = c[n - 2], mid = c[n - 1]
      const to = n + Math.max(0, Math.round(o.fvgExtend))
      let g: SmcFvg | null = null
      if (b.l > a.h && mid.c > a.h && move > th) g = { dir: 'bull', fromIndex: n - 1, toIndex: to, top: b.l, bottom: a.h, confirmIndex: n, filledIndex: null }
      else if (b.h < a.l && mid.c < a.l && -move > th) g = { dir: 'bear', fromIndex: n - 1, toIndex: to, top: a.l, bottom: b.h, confirmIndex: n, filledIndex: null }
      if (g) { fvgs.push(g); liveFvgs.push(g) }
    }
  }

  const last = N - 1
  const keep = (s: SmcStructure) => {
    const show = s.scope === 'internal' ? (s.dir === 'bull' ? o.internalBull : o.internalBear) : (s.dir === 'bull' ? o.swingBull : o.swingBear)
    return (s.scope === 'internal' ? o.internal : o.swing) && (show === 'All' || show === s.kind)
  }
  let st = structures.filter(keep), eqs = equal, pts = o.swingPoints ? points : []
  if (o.mode === 'Present') { // LuxAlgo deletes the previous drawing of the same kind
    st = latestBy(st, (s) => `${s.scope}${s.dir}`); eqs = latestBy(eqs, (e) => e.kind)
    pts = latestBy(pts, (p) => (p.kind === 'HH' || p.kind === 'LH' ? 'top' : 'btm'))
  }
  let zones: SmcZones | null = null
  if (o.zones && N > 0) {
    const up = trailUp, dn = trailDn, from = Math.max(swing.hi?.index ?? 0, swing.lo?.index ?? 0)
    zones = {
      fromIndex: from, toIndex: last, confirmIndex: last,
      premium: { top: up, bottom: 0.95 * up + 0.05 * dn },
      equilibrium: { top: 0.525 * up + 0.475 * dn, bottom: 0.525 * dn + 0.475 * up },
      discount: { top: 0.95 * dn + 0.05 * up, bottom: dn },
    }
  }
  const strongWeak = o.strongWeak && N > 0 ? {
    high: { index: trailUpX, price: trailUp, strong: swing.trend < 0 },
    low: { index: trailDnX, price: trailDn, strong: swing.trend > 0 },
    confirmIndex: last,
  } : null
  return { structures: st, orderBlocks: obs, equal: o.eq ? eqs : [], fvgs, swingPoints: pts, zones, strongWeak }
}

function latestBy<T>(xs: T[], key: (x: T) => string): T[] {
  const m = new Map<string, T>()
  for (const x of xs) m.set(key(x), x)
  return [...m.values()]
}

/** What LuxAlgo draws: per scope the most recent unbroken blocks (count from the options), plus broken ones if asked. */
export function visibleOrderBlocks(r: SmcResult, o: SmcOpts): SmcOrderBlock[] {
  const out: SmcOrderBlock[] = []
  for (const [scope, on, count] of [['internal', o.obInternal, o.obInternalCount], ['swing', o.obSwing, o.obSwingCount]] as const) {
    if (!on) continue
    const mine = r.orderBlocks.filter((b) => b.scope === scope)
    out.push(...mine.filter((b) => b.mitigatedIndex === null).slice(-count))
    if (o.obMitigated) out.push(...mine.filter((b) => b.mitigatedIndex !== null))
  }
  return out
}

// LuxAlgo's default colours (2022 source; `color.new(x, 80)` = 20 % opacity).
export const SMC_COLORS = {
  bull: '#089981', bear: '#F23645', mono: '#b2b5be',
  obInternalBull: 'rgba(49,121,245,0.2)', obInternalBear: 'rgba(247,124,128,0.2)',
  obSwingBull: 'rgba(24,72,204,0.2)', obSwingBear: 'rgba(178,40,51,0.2)', obMitigated: 'rgba(99,99,99,0.2)',
  fvgBull: 'rgba(0,255,104,0.3)', fvgBear: 'rgba(255,0,8,0.3)',
  premium: 'rgba(242,54,69,0.2)', equilibrium: 'rgba(120,123,134,0.2)', discount: 'rgba(8,153,129,0.2)',
  premiumText: '#F23645', equilibriumText: '#b2b5be', discountText: '#089981',
}
const FONT_PX: Record<SmcSize, number> = { tiny: 9, small: 11, normal: 13 }

type Target = Parameters<IPrimitivePaneRenderer['draw']>[0]

export class SmcPrimitive implements ISeriesPrimitive<Time> {
  private chart: IChartApi | null = null
  private series: ISeriesApi<SeriesType> | null = null
  private request: (() => void) | null = null
  private opts: SmcOpts = SMC_DEFAULTS
  private memo: { candles: Candle[]; key: string; r: SmcResult } | null = null
  private readonly candles: () => Candle[]
  private readonly views: IPrimitivePaneView[]

  constructor(candles: () => Candle[]) {
    this.candles = candles
    this.views = [ // boxes under the candles, lines and labels over them
      { zOrder: () => 'bottom', renderer: () => ({ draw: (t) => this.paint(t, true) } satisfies IPrimitivePaneRenderer) },
      { zOrder: () => 'normal', renderer: () => ({ draw: (t) => this.paint(t, false) } satisfies IPrimitivePaneRenderer) },
    ]
  }

  attached(p: SeriesAttachedParameter<Time>) { this.chart = p.chart as IChartApi; this.series = p.series; this.request = p.requestUpdate }
  detached() { this.chart = null; this.series = null; this.request = null }
  updateAllViews() {}
  paneViews() { return this.views }

  set(opts: SmcOpts) { this.opts = opts; this.request?.() }

  private result(): SmcResult {
    const c = this.candles(), key = JSON.stringify(this.opts)
    if (this.memo?.candles !== c || this.memo.key !== key) this.memo = { candles: c, key, r: smc(c, this.opts) }
    return this.memo.r
  }

  private paint(target: Target, boxes: boolean) {
    const chart = this.chart, series = this.series, o = this.opts
    if (!chart || !series || !o.on) return
    const N = this.candles().length
    if (!N) return
    const r = this.result(), ts = chart.timeScale(), vis = ts.getVisibleLogicalRange()
    if (!vis) return
    const last = N - 1, lo = vis.from - 1, hi = vis.to + 1
    const inView = (a: number, b: number) => b >= lo && a <= hi
    const X = (i: number) => ts.logicalToCoordinate(i as Logical), Y = (p: number) => series.priceToCoordinate(p)
    target.useMediaCoordinateSpace(({ context: ctx, mediaSize: { width: W } }) => {
      ctx.save()
      const box = (a: number, b: number | null, top: number, bot: number, fill: string) => {
        const xa = X(a), xb = b === null ? W : X(b), y1 = Y(top), y2 = Y(bot)
        if (xa === null || xb === null || y1 === null || y2 === null) return
        ctx.fillStyle = fill
        ctx.fillRect(xa, Math.min(y1, y2), xb - xa, Math.max(1, Math.abs(y2 - y1)))
      }
      // `span`: the visible x range of the zone or line the text names; the text stays on it (paint.ts fitX)
      const text = (s: string, x: number, y: number, color: string, size: SmcSize, below: boolean, align: CanvasTextAlign = 'center', span?: [number, number]) => {
        ctx.font = `${FONT_PX[size]}px system-ui, sans-serif`
        ctx.fillStyle = color; ctx.textAlign = align; ctx.textBaseline = below ? 'top' : 'bottom'
        ctx.fillText(s, span ? fitX(x, align, ctx.measureText(s).width, span[0], span[1], W) : x, below ? y + 2 : y - 2)
      }
      const line = (a: number, pa: number, b: number, pb: number, color: string, dash: number[]) => {
        const xa = X(a), xb = X(b), ya = Y(pa), yb = Y(pb)
        if (xa === null || xb === null || ya === null || yb === null) return null
        ctx.strokeStyle = color; ctx.lineWidth = 1; ctx.setLineDash(dash)
        ctx.beginPath(); ctx.moveTo(xa, Math.round(ya) + 0.5); ctx.lineTo(xb, Math.round(yb) + 0.5); ctx.stroke()
        return { x: (xa + xb) / 2, y: (ya + yb) / 2, span: [Math.min(xa, xb), Math.max(xa, xb)] as [number, number] }
      }
      const mono = o.style === 'Monochrome', col = SMC_COLORS
      const bull = mono ? col.mono : col.bull, bear = mono ? col.mono : col.bear

      if (boxes) {
        if (r.zones && inView(r.zones.fromIndex, r.zones.toIndex)) {
          const z = r.zones
          box(z.fromIndex, z.toIndex, z.premium.top, z.premium.bottom, mono ? 'rgba(93,96,107,0.2)' : col.premium)
          box(z.fromIndex, z.toIndex, z.equilibrium.top, z.equilibrium.bottom, col.equilibrium)
          box(z.fromIndex, z.toIndex, z.discount.top, z.discount.bottom, mono ? 'rgba(93,96,107,0.2)' : col.discount)
        }
        for (const b of visibleOrderBlocks(r, o)) {
          const end = b.mitigatedIndex
          if (!inView(b.fromIndex, end ?? Infinity)) continue
          const fill = end !== null ? col.obMitigated : b.scope === 'internal'
            ? (b.dir === 'bull' ? col.obInternalBull : col.obInternalBear) : (b.dir === 'bull' ? col.obSwingBull : col.obSwingBear)
          box(b.fromIndex, end, b.top, b.bottom, mono ? (b.dir === 'bull' ? 'rgba(178,181,190,0.2)' : 'rgba(93,96,107,0.2)') : fill)
        }
        if (o.fvg) for (const g of r.fvgs) {
          if (g.filledIndex !== null || !inView(g.fromIndex, g.toIndex)) continue
          box(g.fromIndex, g.toIndex, g.top, g.bottom, mono ? 'rgba(178,181,190,0.3)' : g.dir === 'bull' ? col.fvgBull : col.fvgBear)
        }
        ctx.restore()
        return
      }

      for (const s of r.structures) {
        if (!inView(s.fromIndex, s.toIndex)) continue
        const css = s.dir === 'bull' ? bull : bear
        const m = line(s.fromIndex, s.price, s.toIndex, s.price, css, s.scope === 'internal' ? [4, 3] : [])
        if (m) text(s.kind, m.x, m.y, css, s.scope === 'internal' ? o.internalLabel : o.swingLabel, s.dir === 'bear', 'center', m.span)
      }
      for (const e of r.equal) {
        if (!inView(e.fromIndex, e.toIndex)) continue
        const css = e.kind === 'EQH' ? bear : bull
        const m = line(e.fromIndex, e.fromPrice, e.toIndex, e.price, css, [1, 2])
        if (m) text(e.kind, m.x, Y(e.price) ?? m.y, css, o.eqLabel, e.kind === 'EQL', 'center', m.span)
      }
      ctx.setLineDash([])
      for (const p of r.swingPoints) {
        if (!inView(p.index, p.index)) continue
        const x = X(p.index), y = Y(p.price)
        if (x === null || y === null) continue
        const top = p.kind === 'HH' || p.kind === 'LH'
        text(p.kind, x, y, top ? bear : bull, 'small', !top)
      }
      if (r.zones && inView(r.zones.fromIndex, r.zones.toIndex)) {
        const z = r.zones, xm = xOfLogical(ts, (z.fromIndex + z.toIndex) / 2), xl = X(z.fromIndex), xr = X(z.toIndex)
        const yp = Y(z.premium.top), yd = Y(z.discount.bottom), ye = Y((z.equilibrium.top + z.equilibrium.bottom) / 2)
        const zs: [number, number] | undefined = xl !== null && xr !== null ? [xl, xr] : undefined
        if (xm !== null && yp !== null) text('Premium', xm, yp, mono ? col.mono : col.premiumText, 'small', true, 'center', zs)
        if (xm !== null && yd !== null) text('Discount', xm, yd, mono ? col.mono : col.discountText, 'small', false, 'center', zs)
        if (xr !== null && ye !== null) text('Equilibrium', xr + 4, ye, col.equilibriumText, 'small', false, 'left')
      }
      if (r.strongWeak) {
        const end = last + 20
        for (const [lv, top] of [[r.strongWeak.high, true], [r.strongWeak.low, false]] as const) {
          if (!inView(lv.index, end)) continue
          const css = top ? bear : bull
          const m = line(lv.index, lv.price, end, lv.price, css, [])
          const xe = X(end), y = Y(lv.price)
          if (m && xe !== null && y !== null) text(`${lv.strong ? 'Strong' : 'Weak'} ${top ? 'High' : 'Low'}`, xe, y, css, 'tiny', !top, 'right')
        }
      }
      ctx.restore()
    })
  }
}
