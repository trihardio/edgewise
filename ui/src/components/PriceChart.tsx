// The chart pane on Lightweight Charts v5: price series (candles, bars, line, area, baseline), volume, indicators,
// the trader's drawings and the plan's position box, and the shown backtest's trades.
// The chart is created once; the price series is swapped when the chart type changes; data refreshes only replace data.
import {
  AreaSeries, BarSeries, BaselineSeries, CandlestickSeries, createChart, createSeriesMarkers, CrosshairMode, HistogramSeries,
  LineSeries, LineStyle, PriceScaleMode, TickMarkType,
  type IChartApi, type IPriceLine, type ISeriesApi, type ISeriesMarkersPluginApi, type SeriesMarker, type SeriesType, type Time, type UTCTimestamp,
} from 'lightweight-charts'
import { AlarmClockPlus, Minus, Plus } from 'lucide-react'
import { memo, useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { api, useQuery, type Candle, type Candles, type Meta, type StructureMap, type TvDrawings } from '../api'
import { withTick } from '../chart/binancelive'
import { addDrawing, draw, drawingsOf, isShown, pinBox, posStyle, resetTransient, styleOf, unplaced, type Drawing } from '../chart/drawings'
import { atr14, roundTo } from '../chart/geometry'
import { hlineOptions, shownOn } from '../chart/drawstyle'
import { barAt, barClose, closesAt, keepView, replayFuture } from '../chart/geometry'
import { attachInput } from '../chart/input'
import { Legend } from '../chart/Legend'
import { BandFill, RsiZones } from '../chart/bandfill'
import { LastTag } from '../chart/lasttag'
import { applyChartSettings, chartSettings } from '../chart/chartSettings'
import { compare, useCompareBars } from '../chart/Compare'
import { feedPrice } from '../chart/AlertDialog'
import { exitReplay, pickReplayStart, replay, setReplayTimes } from '../chart/ReplayBar'
import { cutAt } from '../chart/replay'
import { tfSeconds } from '../chart/ranges'
import { DeltaFlowPrimitive, dfpSpan } from '../chart/deltaflow'
import { histColor, macdWith, maOf, rsi as rsiOf, smaSeries, TV_DEFAULTS } from '../chart/oscillators'
import { IND_DEFAULTS, INDICATORS, NO_RANGES, prefs, rangeKey, STRUCTURE_LAYERS, type ChartType, type IndCfg, type PaneId } from '../chart/prefs'
import { fromShape, positionOf } from '../chart/shapes'
import { TV_DEFAULTS as DRAW_DEFAULTS } from '../chart/tvpresets'
import { SmcPrimitive } from '../chart/smc'
import { VolumeProfilePrimitive, VP_LABEL_BARS } from '../chart/volprofile'
import { boxLevels, DrawingsPrimitive, readPalette, type Env, type PositionCopy } from '../chart/primitive'
import { TvPrimitive } from '../chart/tvdrawings'
import { paperShapes, usePaperBook } from '../chart/paper'
import { PaperLines } from '../chart/PaperLines'
import { PaperLayer } from '../chart/paperlayer'
import { chartHandle, candleKey, getUi, joinBars, loadCandles, loadOlder, setUi, slideBars, toast, useUi, venueOf } from '../chart/state'
import { fmtDate, fmtNum, fmtSigned, marketOf, priceDecimals, tickerOf } from '../lib/format'
import { useLiveBar } from '../lib/livefeed'
import { getState, planFor, useStore } from '../lib/store'
import { Notice, usePresence } from './ui'

/** Exponential moving average seeded with the simple average of the first `n` closes. Causal. */
export function ema(closes: number[], n: number): (number | null)[] {
  const out: (number | null)[] = closes.map(() => null)
  if (closes.length < n) return out
  const k = 2 / (n + 1)
  let v = closes.slice(0, n).reduce((a, b) => a + b, 0) / n
  out[n - 1] = v
  for (let i = n; i < closes.length; i++) { v = closes[i] * k + v * (1 - k); out[i] = v }
  return out
}

/** Simple moving average of the last `n` closes. Causal: bar i uses bars i-n+1..i. */
export function sma(closes: number[], n: number): (number | null)[] {
  const out: (number | null)[] = closes.map(() => null)
  let sum = 0
  for (let i = 0; i < closes.length; i++) {
    sum += closes[i]
    if (i >= n) sum -= closes[i - n]
    if (i >= n - 1) out[i] = sum / n
  }
  return out
}

// Lightweight Charts draws in UTC. Shifting each time by the display zone's offset puts the axis,
// day boundaries and crosshair in that zone (the library's documented approach).
function zoneShift(tz: string) {
  const f = new Intl.DateTimeFormat('en-US', {
    timeZone: tz, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric', second: 'numeric',
  })
  return (t: number) => {
    const p = Object.fromEntries(f.formatToParts(new Date(t * 1000)).map((x) => [x.type, x.value]))
    return Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour, +p.minute, +p.second) / 1000
  }
}

// Lightweight Charts needs literal colours: read the tokens from CSS (styles/tokens.css) when the chart is built.
// Colours come from tokens.css (the --chart-* set is Rassam's TradingView chart, config/tradingview/). The canvas
// normalises any CSS colour (e.g. `rgb(74 74 74 / 0.06)`) to #rrggbb or rgba(), the forms lightweight-charts parses.
const swatch = typeof document !== 'undefined' ? document.createElement('canvas').getContext('2d') : null
export const cssVar = (name: string) => {
  const raw = getComputedStyle(document.documentElement).getPropertyValue(name).trim()
  if (!swatch || !raw || name.startsWith('--font')) return raw
  swatch.fillStyle = '#000000'
  swatch.fillStyle = raw
  return String(swatch.fillStyle)
}
/** "#rrggbb" -> "rgba(r, g, b, a)": the tokens are hex, the gradients need alpha. */
const alpha = (hex: string, a: number) => {
  const n = parseInt(hex.slice(1), 16)
  return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${a})`
}

function addMain(c: IChartApi, type: ChartType): ISeriesApi<SeriesType> {
  const up = cssVar('--chart-up'), dn = cssVar('--chart-down'), accent = cssVar('--text-1')
  switch (type) {
    case 'candles':
      return c.addSeries(CandlestickSeries, { upColor: up, downColor: dn, borderUpColor: up, borderDownColor: dn, wickUpColor: up, wickDownColor: dn, priceLineStyle: LineStyle.Dotted })
    case 'bars':
      return c.addSeries(BarSeries, { upColor: up, downColor: dn, priceLineStyle: LineStyle.Dotted })
    case 'line':
      return c.addSeries(LineSeries, { color: accent, lineWidth: 2, priceLineStyle: LineStyle.Dotted })
    case 'area':
      return c.addSeries(AreaSeries, { lineColor: accent, topColor: alpha(accent, 0.4), bottomColor: alpha(accent, 0), lineWidth: 2, priceLineStyle: LineStyle.Dotted })
    case 'baseline':
      return c.addSeries(BaselineSeries, {
        topLineColor: up, topFillColor1: alpha(up, 0.28), topFillColor2: alpha(up, 0.05),
        bottomLineColor: dn, bottomFillColor1: alpha(dn, 0.05), bottomFillColor2: alpha(dn, 0.28), lineWidth: 2, priceLineStyle: LineStyle.Dotted,
      })
  }
}

const RIGHT_MARGIN = 8 // empty bars right of the last candle

interface Layers {
  chart: IChartApi
  main: ISeriesApi<SeriesType> | null
  volume: ISeriesApi<'Histogram'>
  volMa: ISeriesApi<'Line'> // the volume's moving average (Vol settings: off by default, like TradingView)
  inds: Map<string, ISeriesApi<'Line'>>
  cmp: Map<string, ISeriesApi<'Line'>> // the compared symbols
  syncScale: () => void // tells the bottom bar's buttons the price scale's mode
  markers: ISeriesMarkersPluginApi<Time> | null
  prim: DrawingsPrimitive
  paper: PaperLayer // the open paper position's lines (PaperLines.tsx has its buttons)
  tv: TvPrimitive // the drawings copied from TradingView, read-only, under the trader's own
  dfp: DeltaFlowPrimitive // the Delta Flow Profile, under the candles
  vp: VolumeProfilePrimitive // Volume Profile / Fixed Range
  lastTag?: LastTag // TradingView's price and countdown tag (stopped before the chart is removed)
  smc: SmcPrimitive // Smart Money Concepts after LuxAlgo
  osc: Map<PaneId, ISeriesApi<SeriesType>[]> // RSI and MACD, each in its own pane under the price
  hlines: Map<string, IPriceLine>
}

/** The "+" menu: what can be done at a price (TradingView's, without its order lines: Lemma is paper only). */
function PlusMenu({ at, symbol, dec, right, leaving, onClose }: { at: { y: number; price: number }; symbol: string; dec: number; right: number; leaving: boolean; onClose: () => void }) {
  const ref = useRef<HTMLDivElement>(null)
  useEffect(() => {
    ref.current?.querySelector('button')?.focus()
    const out = (e: MouseEvent) => { if (!ref.current?.contains(e.target as Node)) onClose() }
    const esc = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose() }
    window.addEventListener('mousedown', out); window.addEventListener('keydown', esc)
    return () => { window.removeEventListener('mousedown', out); window.removeEventListener('keydown', esc) }
  }, [onClose])
  const p = roundTo(at.price, dec), txt = fmtNum(p, dec), tk = tickerOf(symbol)
  return (
    <div ref={ref} className="app-menu pc-plus-menu float-in" data-leaving={leaving || undefined} role="menu" aria-label={`At ${txt}`} style={{ top: at.y + 14, right }}>
      <button type="button" role="menuitem" onClick={() => { window.dispatchEvent(new CustomEvent('lemma:add-alert', { detail: { symbol, price: p } })); onClose() }}>
        <AlarmClockPlus size={18} strokeWidth={1.5} aria-hidden="true" /><span>Add alert on {tk} at {txt}</span><kbd>⌥ A</kbd>
      </button>
      <hr />
      <button type="button" role="menuitem" onClick={() => { addDrawing(symbol, { kind: 'hline', p }); onClose() }}>
        <Minus size={18} strokeWidth={1.5} aria-hidden="true" /><span>Draw horizontal line at {txt}</span><kbd>⌥ H</kbd>
      </button>
    </div>
  )
}

function PriceChartImpl({ meta, symbol, tf }: { meta: Meta; symbol: string; tf: string }) {
  const key = candleKey(symbol, tf)
  const q = useQuery<Candles>(key, () => loadCandles(symbol, tf), 30_000)
  const tvq = useQuery<TvDrawings>('tv:' + symbol, () => api.tvDrawings(symbol))
  const structure = prefs.use((p) => p.structure)
  const tvTaken = draw.use((s) => s.tvTaken[symbol]) // the copies that are now the trader's own drawings
  const copies = useRef<Drawing[]>([]) // the rest, as the drawings they become when pressed
  const positionCopies = useRef<PositionCopy[]>([]) // the copied long/short positions: the plan's box when pressed (adoptPosition)
  const tvGone = draw.use((s) => !!s.tvGone[symbol]) // Remove drawings took this symbol's TradingView copies off
  // the computed structure map for this symbol and timeframe (research/structure_map.py); its own cache key, since the
  // Desk's report charts ask for a different number of bars
  const smq = useQuery<StructureMap>(structure ? `chart-structure:${symbol}:${tf}` : null, () => api.structureMap(symbol, tf, 1000), 300_000)
  const paperq = usePaperBook() // the paper position (PaperLines) and pending orders (rays)
  const live = q.data?.candles
  // older bars loaded by scrolling left stay for this symbol and timeframe; each live refresh joins onto their end.
  // Adjusted during render (React's "storing information from previous renders"), so no frame shows the bare window.
  const [hist, setHist] = useState<{ key: string; live?: Candle[]; bars: Candle[]; done: boolean }>({ key: '', bars: [], done: false })
  if (live && (hist.key !== key || hist.live !== live)) {
    const same = hist.key === key
    const bars = same ? slideBars(hist.bars, live) : live
    setHist({ key, live, bars, done: same && bars !== live && hist.done })
  }
  const polled = hist.key === key && hist.live === live ? hist.bars : live
  // the last bar moves between refreshes: BINANCE: symbols with Binance's kline socket; US stocks, forex, futures and
  // indices with the LSE relay's ticks when LSE_API_KEY is set (lib/livefeed.ts); anything else waits for the refresh
  const tick = useLiveBar(symbol, tf, polled?.at(-1))
  const allCandles = useMemo(() => (polled && tick ? withTick(polled, tick) : polled), [polled, tick])
  // bar replay (ReplayBar.tsx): the chart shows the bars up to the replay bar; alerts keep watching the live close
  const replayAt = replay.use((r) => r.at), replayPicking = replay.use((r) => r.picking)
  const closeOf = useCallback((b: Candle) => barClose(marketOf(symbol), b.t, tfSeconds(tf) ?? 0), [symbol, tf])
  useEffect(() => { if (allCandles) setReplayTimes(allCandles.map(closeOf)) }, [allCandles, closeOf])
  // not from saved bars still waiting for their refresh: an hours-old close would ring an alert
  useEffect(() => { const b = allCandles?.at(-1); if (b && (tick || !q.loading)) feedPrice(symbol, b.c) }, [allCandles, symbol]) // eslint-disable-line react-hooks/exhaustive-deps
  const candles = useMemo(() => {
    const cut = allCandles && cutAt(allCandles, replayAt, closeOf)
    if (cut && cut !== allCandles && cut.length) replayFuture(cut, allCandles, marketOf(symbol)) // the long/short box keeps its place in replay
    return cut
  }, [allCandles, replayAt, symbol, closeOf])
  const allRef = useRef(allCandles); allRef.current = allCandles
  const tz = meta.display_timezone
  const shift = useMemo(() => zoneShift(tz), [tz])

  const type = prefs.use((p) => p.type)
  const volumeOn = prefs.use((p) => p.volume)
  const indIds = prefs.use((p) => p.indicators)
  const dfp = prefs.use((p) => p.dfp)
  const vp = prefs.use((p) => p.vp)
  const smcOpts = prefs.use((p) => p.smc)
  const allOff = prefs.use((p) => p.indAllOff) // the toolbar eye's "Hide indicators"
  const hiddenKey = (allOff ? '*,' : '') + prefs.use((p) => p.hidden).join(',') // and each one's own eye on its legend line
  const indCfg = prefs.use((p) => p.indCfg), indOff = prefs.use((p) => p.indOff) // each one's settings dialog
  const cfgKey = JSON.stringify(indCfg)
  const cfg = (id: string): IndCfg => ({ ...IND_DEFAULTS[id], ...indCfg[id] })
  const visKey = `${hiddenKey}|${JSON.stringify(indOff)}|${tf}` // hidden by the eye, or not shown on this timeframe
  const indShown = (id: string) => !allOff && !hiddenKey.split(',').includes(id) && !(indOff[id] ?? []).includes(tf)
  const ranges = prefs.use((p) => p.ranges[rangeKey(symbol, tf)]) ?? NO_RANGES // the picked candles the profiles count
  const paneIds = prefs.use((p) => p.panes)
  const paneKey = paneIds.join(',')
  const indKey = indIds.join(',')
  const tool = draw.use((s) => s.tool)
  const drawHidden = draw.use((s) => s.hidden) // Hide drawings takes the paper lines too, as before
  const paperPos = paperq.data?.positions.find((p) => p.symbol === symbol) // one per symbol in each book; Rassam's own comes first
  const scale = useUi((u) => u.scale)

  const box = useRef<HTMLDivElement>(null)
  const layers = useRef<Layers | null>(null)
  const shown = useRef<{ key: string; symbol: string; candles: Candle[] } | null>(null) // what the chart is drawing now
  const symRef = useRef(symbol); symRef.current = symbol
  const tfRef = useRef(tf); tfRef.current = tf
  const [plus, setPlus] = useState<{ y: number; price: number } | null>(null) // the "+" beside the price axis at the crosshair
  const [plusMenu, setPlusMenu] = useState<{ y: number; price: number } | null>(null)
  const plusShown = usePresence(!!plusMenu) // the "+" menu stays for its exit
  const lastPlus = useRef(plusMenu)
  if (plusMenu) lastPlus.current = plusMenu
  const closePlus = useCallback(() => setPlusMenu(null), [])
  const plusHover = useRef(false)
  const decRef = useRef(2)
  const title = useRef(''); title.current = `${tickerOf(symbol)} · ${tf} · ${venueOf(symbol, meta)}`
  const [hover, setHover] = useState<number | null>(null)
  const [gen, setGen] = useState(0) // bumped when the price series is replaced, so effects that need it run again

  // scrolled near the first bar: fetch the page before it. One at a time; after an error wait 30 s, not every scroll tick.
  const olderReq = useRef({ busy: false, pauseUntil: 0 })
  const wantOlder = useRef(() => {})
  wantOlder.current = () => {
    const o = olderReq.current
    if (o.busy || Date.now() < o.pauseUntil || !candles?.length || hist.key !== key || hist.done) return
    o.busy = true
    const first = candles[0].t
    loadOlder(symbol, tf, first)
      .then((r) => setHist((h) => {
        if (h.key !== key || h.bars[0]?.t !== first) return h // switched symbol or timeframe, or the window started again, meanwhile
        const bars = joinBars(r.candles, h.bars)
        return bars.length > h.bars.length ? { ...h, bars } : { ...h, done: true }
      }))
      .catch((e) => {
        o.pauseUntil = Date.now() + 30_000
        toast(`Couldn't load older ${tf} bars: ${e instanceof Error ? e.message : String(e)}`)
      })
      .finally(() => { o.busy = false })
  }

  const closes = useMemo(() => candles?.map((c) => c.c) ?? [], [candles])
  const indVals = useMemo(() => {
    const out: Record<string, (number | null)[]> = {}
    for (const d of INDICATORS) if (indKey.split(',').includes(d.id)) out[d.id] = (d.kind === 'ema' ? ema : sma)(closes, Number(cfg(d.id).length) || d.n)
    return out
  }, [closes, indKey, cfgKey])
  const oscVals = useMemo(() => {
    const R = cfg('rsi'), M = cfg('macd')
    const rsi = paneKey.includes('rsi') ? rsiOf(closes, Number(R.length)) : null
    return {
    rsi,
    rsiMa: rsi && R.maType !== 'None' ? maOf(rsi, Number(R.maLength), String(R.maType)) : null, // TradingView's RSI-based MA
    macd: paneKey.includes('macd') ? macdWith(closes, Number(M.fast), Number(M.slow), Number(M.signal), String(M.oscMa), String(M.sigMa)) : null,
    }
  }, [closes, paneKey, cfgKey])

  const env = useMemo<Env>(() => ({
    // none while a new symbol loads: the bars on screen are still the old one's, and nothing may be drawn or saved from them
    candles: () => (shown.current?.symbol === symRef.current ? shown.current.candles : []),
    symbol: () => symRef.current,
    tf: () => tfRef.current,
    decimals: () => decRef.current,
    plan: () => planFor(getState(), symRef.current),
    // checked against the store, not the last render: a copy is never taken twice
    copies: () => { const gone = draw.get().tvTaken[symRef.current]; return gone ? copies.current.filter((d) => !gone.includes(d.id.slice('tv:'.length))) : copies.current },
    positions: () => { const gone = draw.get().tvTaken[symRef.current]; return gone ? positionCopies.current.filter((c) => !gone.includes(c.id)) : positionCopies.current },
  }), [])

  // ── create once ──
  useEffect(() => {
    const el = box.current!
    const text2 = cssVar('--chart-scale-text'), line = cssVar('--line'), grid = cssVar('--chart-grid'), mute = cssVar('--chart-crosshair'), font = cssVar('--font-num')
    const utc = (o: Intl.DateTimeFormatOptions) => new Intl.DateTimeFormat('en-GB', { timeZone: 'UTC', ...o })
    const fYear = utc({ year: 'numeric' }), fMonth = utc({ month: 'short' }), fDay = utc({ day: 'numeric', month: 'short' })
    const fTime = utc({ hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })
    const fDate = utc({ day: '2-digit', month: 'short', year: '2-digit' })
    const fFull = utc({ day: '2-digit', month: 'short', year: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })
    const cross = { color: mute, style: LineStyle.Dashed, width: 1 as const, labelBackgroundColor: cssVar('--active') }
    const c = createChart(el, {
      autoSize: true, // the library's own ResizeObserver on the pane
      layout: { background: { color: cssVar('--chart-bg') }, textColor: text2, fontFamily: font, fontSize: 12 },
      grid: { vertLines: { color: grid, style: LineStyle.Solid }, horzLines: { color: grid, style: LineStyle.Solid } },
      rightPriceScale: { borderColor: line, scaleMargins: { top: 0.08, bottom: 0.2 } },
      timeScale: {
        borderColor: line, timeVisible: true, secondsVisible: false, rightOffset: RIGHT_MARGIN,
        tickMarkFormatter: (t: Time, type: TickMarkType) => {
          const d = new Date((t as number) * 1000)
          return type === TickMarkType.Year ? fYear.format(d) : type === TickMarkType.Month ? fMonth.format(d)
            : type === TickMarkType.DayOfMonth ? fDay.format(d) : fTime.format(d)
        },
      },
      localization: { locale: 'en-GB', timeFormatter: (t: Time) => ((tfSeconds(tfRef.current) ?? 0) >= 86_400 ? fDate : fFull).format(new Date((t as number) * 1000)) },
      crosshair: { mode: CrosshairMode.Normal, vertLine: cross, horzLine: cross },
    })
    // volume sits in the bottom 20% on its own scale, drawn first so candles and lines stay on top
    const volume = c.addSeries(HistogramSeries, { priceFormat: { type: 'volume' }, priceScaleId: '', lastValueVisible: false, priceLineVisible: false })
    volume.priceScale().applyOptions({ scaleMargins: { top: 0.8, bottom: 0 } })
    const volMa = c.addSeries(LineSeries, { priceScaleId: '', lineWidth: 1, visible: false, priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false })
    const L: Layers = { chart: c, main: null, volume, volMa, inds: new Map(), cmp: new Map(), syncScale: () => {}, markers: null, prim: new DrawingsPrimitive(env, readPalette(cssVar)), tv: new TvPrimitive(() => env.candles()), dfp: new DeltaFlowPrimitive(() => env.candles(), { text: cssVar('--text-1'), accent: cssVar('--accent'), font }), vp: new VolumeProfilePrimitive(() => env.candles()), smc: new SmcPrimitive(() => env.candles()), paper: new PaperLayer(() => env.candles(), () => L.lastTag?.rect ?? null, (v) => fmtNum(v, decRef.current), cssVar('--font-num'), posStyle, () => decRef.current), osc: new Map(), hlines: new Map() }
    layers.current = L
    document.fonts.ready.then(() => layers.current?.chart.applyOptions({ layout: { fontFamily: font } }))

    // replay: the start bar is picked with a click (by bar index: chart times are shifted to the display zone)
    c.subscribeClick((p) => {
      const all = allRef.current
      if (!replay.get().picking || p.logical === undefined || !all?.length) return
      const i = Math.max(0, Math.min(all.length - 1, Math.round(p.logical)))
      pickReplayStart(barClose(marketOf(symRef.current), all[i].t, tfSeconds(tfRef.current) ?? 0))
    })
    c.subscribeCrosshairMove((p) => {
      setHover(p.logical === undefined || p.point === undefined ? null : Math.round(p.logical))
      const price = p.point && L.main ? L.main.coordinateToPrice(p.point.y) : null
      L.paper.hover(p.point && (p.paneIndex ?? 0) === 0 ? p.point : null)
      if (p.point && price !== null) setPlus({ y: p.point.y, price })
      else window.setTimeout(() => { if (!plusHover.current) setPlus(null) }, 250) // the pointer may be on its way to the "+"
    })

    const ts = () => c.timeScale()
    const right = () => c.priceScale('right')
    const syncScale = () => {
      const o = right().options()
      const next = { log: o.mode === PriceScaleMode.Logarithmic, percent: o.mode === PriceScaleMode.Percentage, invert: o.invertScale, auto: o.autoScale }
      const cur = getUi().scale
      if (cur.log !== next.log || cur.percent !== next.percent || cur.invert !== next.invert || cur.auto !== next.auto) setUi({ scale: next })
    }
    L.syncScale = syncScale
    syncScale() // a new chart starts on the normal scale, whatever the last one showed
    const stopAuto = () => { if (right().options().autoScale) { right().applyOptions({ autoScale: false }); syncScale() } }
    // Zooming out by hand, however it is done, stops autoscale (Rassam, 2026-12-20). By hand: a wheel or pinch moments ago,
    // or a button held on the time axis. Data loading, ranges and resets widen the view too, but with neither.
    let byHand = 0, held = false, span: number | null = null
    const wheeled = () => { byHand = performance.now() }
    const press = (e: MouseEvent) => { held = e.button === 0 }
    const lift = () => { held = false }
    el.addEventListener('wheel', wheeled, { capture: true, passive: true })
    el.addEventListener('mousedown', press, true)
    window.addEventListener('mouseup', lift)
    c.timeScale().subscribeVisibleLogicalRangeChange((r) => {
      if (!r) return
      if (r.from < 50) wantOlder.current()
      const now = r.to - r.from
      if (span !== null && now > span + 1e-6 && (held || performance.now() - byHand < 250)) stopAuto()
      span = now
    })
    // dragging or wheeling the price axis turns autoscale off inside the library, with no event: look again afterwards
    const lookAgain = () => requestAnimationFrame(syncScale)
    // dragging the chart up or down turns autoscale off so the price follows the hand, like TradingView
    let drag: { y: number } | null = null
    const dragDown = (e: MouseEvent) => { drag = e.button === 0 && draw.get().tool === 'cursor' && !e.shiftKey ? { y: e.clientY } : null }
    const dragMove = (e: MouseEvent) => {
      if (!drag || !(e.buttons & 1) || Math.abs(e.clientY - drag.y) < 4) return
      drag = null
      stopAuto()
    }
    const dragUp = () => { drag = null }
    el.addEventListener('mousedown', dragDown)
    window.addEventListener('mousemove', dragMove)
    window.addEventListener('mouseup', dragUp)
    // ⇧ + scroll zooms the price axis around the price under the pointer, like TradingView (a plain scroll zooms time).
    // macOS turns a ⇧ + vertical scroll into a horizontal one, so either delta counts.
    const shiftZoom = (e: WheelEvent) => {
      if (!e.shiftKey || !L.main) return
      const ps = right(), r = ps.getVisibleRange()
      const d = Math.abs(e.deltaY) >= Math.abs(e.deltaX) ? e.deltaY : e.deltaX
      if (!r || !d) return
      e.preventDefault(); e.stopPropagation()
      const box = el.getBoundingClientRect()
      const mode = ps.options().mode
      const k = Math.exp(Math.max(-0.5, Math.min(0.5, d * 0.0025))) // scroll down widens the range (zoom out)
      // the price under the pointer; in % mode the range is in percent, so zoom about its middle instead
      // shortcut: % mode zooms about the middle, not the pointer; upgrade if Rassam zooms in % mode often
      const priced = mode !== PriceScaleMode.Percentage && mode !== PriceScaleMode.IndexedTo100
      const at = (priced ? L.main.coordinateToPrice(e.clientY - box.top) : null) ?? (r.from + r.to) / 2
      ps.setAutoScale(false)
      if (mode === PriceScaleMode.Logarithmic) {
        // lightweight-charts 5.3.0 (latest): in log mode getVisibleRange() returns prices but setVisibleRange() stores
        // its input as log-space values unconverted, which blanked the chart (Rassam, 2026-11-28). Its applyOptions()
        // also changes the mode without converting the range. So in Normal mode the range and coordinateToPrice() read
        // the raw log-space values: zoom there (straight in log space = about the pointer), then switch back.
        ps.applyOptions({ mode: PriceScaleMode.Normal })
        const u = ps.getVisibleRange(), uAt = L.main.coordinateToPrice(e.clientY - box.top)
        if (u && uAt !== null) ps.setVisibleRange({ from: uAt - (uAt - u.from) * k, to: uAt + (u.to - uAt) * k })
        ps.applyOptions({ mode: PriceScaleMode.Logarithmic })
        const after = ps.getVisibleRange() // a library that starts converting would land here with nonsense: start over
        if (!after || !(after.from > 0) || !(after.to > after.from) || !Number.isFinite(after.to)) ps.setAutoScale(true)
      } else {
        ps.setVisibleRange({ from: at - (at - r.from) * k, to: at + (r.to - at) * k })
      }
      syncScale()
    }
    el.addEventListener('wheel', shiftZoom, { capture: true, passive: false })
    el.addEventListener('mouseup', lookAgain)
    el.addEventListener('wheel', lookAgain, { passive: true })
    el.addEventListener('dblclick', lookAgain)

    const handle = {
      scrollBars: (n: number) => ts().scrollToPosition(ts().scrollPosition() + n, false),
      scrollFar: (dir: 1 | -1) => {
        const r = ts().getVisibleLogicalRange()
        const step = Math.max(10, Math.round(r ? (r.to - r.from) / 2 : 50))
        ts().scrollToPosition(ts().scrollPosition() + dir * step, false)
      },
      zoom: (f: number) => {
        const r = ts().getVisibleLogicalRange()
        if (!r) return
        if (f > 1) stopAuto()
        const w = Math.max(10, (r.to - r.from) * f) // keep the right edge, like TradingView
        ts().setVisibleLogicalRange({ from: r.to - w, to: r.to })
      },
      reset: () => { ts().resetTimeScale(); right().applyOptions({ autoScale: true }); syncScale() },
      toggle: (what: 'invert' | 'log' | 'percent' | 'auto') => {
        const o = right().options()
        if (what === 'invert') right().applyOptions({ invertScale: !o.invertScale })
        if (what === 'log') right().applyOptions({ mode: o.mode === PriceScaleMode.Logarithmic ? PriceScaleMode.Normal : PriceScaleMode.Logarithmic })
        if (what === 'percent') right().applyOptions({ mode: o.mode === PriceScaleMode.Percentage ? PriceScaleMode.Normal : PriceScaleMode.Percentage })
        if (what === 'auto') right().applyOptions({ autoScale: !o.autoScale })
        syncScale()
      },
      snapshot: async () => {
        try {
          const canvas = c.takeScreenshot()
          const g = canvas.getContext('2d') // the legend is HTML, so write the name onto the image
          if (g) { g.font = `600 14px ${font}`; g.fillStyle = text2; g.textBaseline = 'top'; g.fillText(title.current, 12, 10) }
          const blob = await new Promise<Blob | null>((res) => canvas.toBlob(res, 'image/png'))
          if (!blob) throw new Error('the chart could not be drawn to an image')
          await navigator.clipboard.write([new ClipboardItem({ 'image/png': blob })])
          toast('Chart image copied to the clipboard')
        } catch (e) {
          toast(`Couldn't copy the chart image: ${e instanceof Error ? e.message : String(e)}`)
        }
      },
      goToDate: (day: string) => {
        const data = shown.current?.candles
        if (!data?.length) return 'There are no bars loaded to move through.'
        // the first bar on or after that day in the display zone (shifted times are zone-local)
        const target = Date.parse(day + 'T00:00:00Z') / 1000
        const i = data.findIndex((b) => shift(b.t) >= target)
        if (i < 0) return 'That date is after the last loaded bar.'
        if (i === 0 && shift(data[0].t) - target > 86_400) return 'That date is before the first loaded bar. Scroll left to load older bars.'
        const r = ts().getVisibleLogicalRange()
        const half = r ? (r.to - r.from) / 2 : 60
        ts().setVisibleLogicalRange({ from: i - half, to: i + half })
        return null
      },
      live: () => {
        const bars = allRef.current, last = bars?.at(-1)
        return last ? { symbol: symRef.current, price: last.c, atr: atr14(bars!) } : null
      },
      bounds: () => {
        const data = shown.current?.candles
        return data?.length ? { first: shift(data[0].t), last: shift(data[data.length - 1].t) } : null
      },
      showRange: (span: number | 'all') => {
        const data = shown.current?.candles
        if (!data?.length) return 'There are no bars loaded yet.'
        if (span === 'all') { ts().fitContent(); return null }
        const from = data.findIndex((b) => b.t >= data[data.length - 1].t - span)
        ts().setVisibleLogicalRange({ from: Math.max(0, from) - 0.5, to: data.length - 1 + ts().options().rightOffset })
        return data[0].t > data[data.length - 1].t - span
          ? `Only ${data.length} bars are loaded, from ${fmtDate(data[0].t, tz)}. Scroll left to load older bars.`
          : null
      },
    }
    chartHandle.current = handle
    const detachInput = attachInput({ el, chart: c, series: () => L.main, prim: L.prim, candles: env.candles, symbol: env.symbol, copies: env.copies, positions: env.positions, picking: () => replay.get().picking })
    return () => {
      detachInput()
      el.removeEventListener('wheel', wheeled, true)
      el.removeEventListener('mousedown', press, true)
      window.removeEventListener('mouseup', lift)
      el.removeEventListener('wheel', shiftZoom, { capture: true })
      el.removeEventListener('mousedown', dragDown)
      window.removeEventListener('mousemove', dragMove)
      window.removeEventListener('mouseup', dragUp)
      el.removeEventListener('mouseup', lookAgain)
      el.removeEventListener('wheel', lookAgain)
      el.removeEventListener('dblclick', lookAgain)
      chartHandle.current = null
      L.lastTag?.detached() // its timer would ask a removed chart to repaint
      c.remove()
      layers.current = null
    }
  }, [shift, env, tz])

  // ── the price series: replaced when the chart type changes ──
  useEffect(() => {
    const L = layers.current
    if (!L) return
    if (L.main) L.chart.removeSeries(L.main) // takes its price lines, markers and primitive with it
    L.hlines.clear()
    const main = addMain(L.chart, type)
    main.setSeriesOrder(1) // above the volume, below the indicator lines
    main.applyOptions({ lastValueVisible: false }) // the LastTag below draws TradingView's tag: price and the countdown to the bar's close
    if (L.lastTag) L.lastTag.detached()
    L.lastTag = new LastTag(() => {
      const cs = shown.current?.candles, b = cs?.[cs.length - 1]
      if (!b || !chartSettings.get().lastPrice) return null
      const secs = tfSeconds(tfRef.current) ?? 0
      return { price: b.c, text: fmtNum(b.c, decRef.current), up: b.c >= b.o, closeAt: secs && chartSettings.get().countdown ? barClose(marketOf(symRef.current), b.t, secs) : null, span: secs }
    }, { up: cssVar('--up'), down: cssVar('--down'), text: '#ffffff', font: cssVar('--font-num') })
    main.attachPrimitive(L.lastTag)
    main.attachPrimitive(L.vp)
    main.attachPrimitive(L.smc)
    main.attachPrimitive(L.dfp)
    main.attachPrimitive(L.tv)
    main.attachPrimitive(L.prim)
    main.attachPrimitive(L.paper) // after lastTag: its axis tags keep clear of that one
    L.markers = createSeriesMarkers(main, [])
    L.main = main
    applyChartSettings(L.chart, main) // the top bar's chart settings (SettingsDialog.tsx)
    setGen((g) => g + 1)
  }, [type, shift, env, tz])

  useEffect(() => chartSettings.subscribe(() => { const L = layers.current; if (L) applyChartSettings(L.chart, L.main) }), [])

  // ── compare: other symbols as lines on the same scale, in % from the first bar shown, like TradingView ──
  const cmp = compare.use((s) => s.symbols)
  const cmpKey = cmp.join(','), comparing = cmp.length > 0
  const cmpBars = useCompareBars(cmp, tf, live, candles?.[0]?.t)
  useEffect(() => {
    const L = layers.current
    if (!L) return
    const want = cmpKey ? cmpKey.split(',') : [], colors = ['--ind-1', '--ind-2', '--ind-3', '--ind-4', '--text-1']
    for (const [sym, sr] of L.cmp) if (!want.includes(sym)) { L.chart.removeSeries(sr); L.cmp.delete(sym) }
    want.forEach((sym, k) => {
      const color = cssVar(colors[k % colors.length]), have = L.cmp.get(sym)
      if (have) have.applyOptions({ color })
      else L.cmp.set(sym, L.chart.addSeries(LineSeries, { color, lineWidth: 2, priceLineVisible: false, lastValueVisible: true, title: tickerOf(sym) }))
    })
  }, [cmpKey, shift, env, tz])
  // in % while comparing, then back to the scale it had
  useEffect(() => {
    const L = layers.current
    if (!L || !comparing) return
    const scale = L.chart.priceScale('right'), before = scale.options().mode
    scale.applyOptions({ mode: PriceScaleMode.Percentage })
    L.syncScale()
    return () => {
      if (layers.current !== L || scale.options().mode !== PriceScaleMode.Percentage) return // the chart is gone, or the mode was changed by hand
      scale.applyOptions({ mode: before })
      L.syncScale()
    }
  }, [comparing, shift, env, tz])

  // ── the Delta Flow Profile follows its settings; the candles are read when it paints ──
  const dfpOn = dfp.on && indShown('dfp') && shownOn(dfp.vis, tf), vpOn = vp.on && indShown('vp') && shownOn(vp.vis, tf), smcOn = smcOpts.on && indShown('smc')
  const currency = meta.markets[marketOf(symbol)]?.currency ?? ''
  useEffect(() => { layers.current?.dfp.set({ ...dfp, on: dfpOn }, ranges, currency) }, [dfp, dfpOn, ranges, currency, gen])
  // with no ranges, Delta Flow sits to the right of the last candle (so does the POC label, with at most one): make room
  const margin = Math.max(RIGHT_MARGIN, dfpOn && !ranges.length ? dfpSpan(dfp).right + (dfp.priceLevels && dfp.labels ? 12 : 2) : 0, vpOn && vp.pocLabel && vp.labels && ranges.length < 2 ? VP_LABEL_BARS + 10 : 0)
  useEffect(() => {
    const ts = layers.current?.chart.timeScale()
    if (ts && ts.options().rightOffset !== margin) ts.applyOptions({ rightOffset: margin }) // setting it also scrolls to the last bar
  }, [margin, gen])
  useEffect(() => { layers.current?.vp.set({ ...vp, on: vpOn }, ranges) }, [vp, vpOn, ranges, gen])
  useEffect(() => { layers.current?.prim.update() }, [ranges, dfpOn, vpOn, gen]) // the ranges' outlines and handles
  useEffect(() => { layers.current?.smc.set({ ...smcOpts, on: smcOn }) }, [smcOpts, smcOn, gen])

  // ── drawings copied from TradingView (until one is pressed: adoptCopy), the structure map and the paper broker's
  // levels: one read-only painter ──
  const structOn = structure && indShown('structure')
  const structOff = prefs.use((p) => p.structureOff)
  useEffect(() => {
    const d = tvq.data?.symbol === symbol && !tvGone ? tvq.data : null
    copies.current = (d?.shapes ?? []).flatMap((s) => (s.props.visible === false ? [] : fromShape(s, DRAW_DEFAULTS) ?? []))
    positionCopies.current = (d?.shapes ?? []).flatMap((s) => { const pos = s.props.visible === false ? null : positionOf(s, d?.mintick ?? null); return pos ? [{ id: s.id, pos }] : [] })
    const sm = structOn && smq.data?.symbol === symbol && smq.data.tf === tf
      // with SMC on, its BOS / CHoCH are the structure and its FVG boxes the gaps: each drawn once
      ? smq.data.drawings.filter((x) => !structOff.includes(x.layer) && !(smcOn && (x.layer === 'structure' || (smcOpts.fvg && x.layer === 'gaps'))))
      : []
    layers.current?.tv.set([...(d?.shapes ?? []).filter((s) => !tvTaken?.includes(s.id)), ...sm, ...paperShapes(paperq.data, symbol)], d?.mintick ?? null)
  }, [tvq.data, tvGone, tvTaken, smq.data, paperq.data, structOn, structOff, smcOn, smcOpts.fvg, symbol, tf, gen])
  // the paper trades' boxes and arrows, open and closed. Not in replay: they would show what comes after its bar
  const tradesOn = !!candles && replayAt === null && !drawHidden
  useEffect(() => {
    const book = tradesOn ? paperq.data : undefined
    layers.current?.paper.setTrades(book ? [...book.trades, ...book.positions].filter((p) => p.symbol === symbol) : [])
  }, [paperq.data, tradesOn, symbol, gen])
  // hidden with the eye: the series stay (values, scale), only their drawing stops
  useEffect(() => {
    const L = layers.current
    if (!L) return
    L.inds.forEach((sr, id) => sr.applyOptions({ visible: indShown(id), color: String(cfg(id).color) || cssVar(INDICATORS.find((d) => d.id === id)?.color ?? '--ind-1') }))
    L.osc.forEach((list, id) => list.forEach((sr) => sr.applyOptions({ visible: indShown(id) })))
  }, [visKey, cfgKey, indKey, paneKey, gen])

  // ── RSI and MACD panes, TradingView's built-in styles (chart/oscillators.ts TV_DEFAULTS) ──
  useEffect(() => {
    const L = layers.current
    if (!L) return
    const c = L.chart
    L.osc.forEach((list) => list.forEach((x) => c.removeSeries(x)))
    L.osc.clear()
    for (let i = c.panes().length - 1; i > 0; i--) if (c.panes()[i].getSeries().length === 0) c.removePane(i)
    const want = paneKey ? (paneKey.split(',') as PaneId[]) : []
    const base = { priceLineVisible: false, lastValueVisible: true, crosshairMarkerVisible: false }
    const dashed = { lineWidth: 1 as const, lineStyle: LineStyle.Dashed, axisLabelVisible: false }
    want.forEach((id, k) => {
      const pane = k + 1
      if (id === 'rsi') {
        const R = TV_DEFAULTS.rsi, C = cfg('rsi'), hi = Number(C.upper), mid = Number(C.middle), lo = Number(C.lower)
        const line = c.addSeries(LineSeries, {
          ...base, color: String(C.line), lineWidth: 1, priceFormat: { type: 'price', precision: 2, minMove: 0.01 },
          // TradingView scales the pane to keep the 70 and 30 bands in view
          autoscaleInfoProvider: (orig: () => { priceRange: { minValue: number; maxValue: number } } | null) => {
            const r = orig()
            return r ? { ...r, priceRange: { minValue: Math.min(r.priceRange.minValue, lo), maxValue: Math.max(r.priceRange.maxValue, hi) } } : r
          },
        }, pane)
        line.createPriceLine({ price: hi, color: R.bandLine, ...dashed })
        line.createPriceLine({ price: mid, color: alpha(R.bandLine, 0.5), ...dashed })
        line.createPriceLine({ price: lo, color: R.bandLine, ...dashed })
        line.attachPrimitive(new BandFill(hi, lo, R.bandFill))
        line.attachPrimitive(new RsiZones(R.overbought, R.oversold))
        const ma = c.addSeries(LineSeries, { ...base, color: String(C.ma), lineWidth: 1, lastValueVisible: false, priceFormat: { type: 'price', precision: 2, minMove: 0.01 } }, pane)
        L.osc.set('rsi', [line, ma])
      } else {
        const M = TV_DEFAULTS.macd, C = cfg('macd')
        const fmt = { type: 'price' as const, precision: Math.max(2, decRef.current), minMove: 1 / 10 ** Math.max(2, decRef.current) }
        const hist = c.addSeries(HistogramSeries, { ...base, priceFormat: fmt }, pane)
        hist.createPriceLine({ price: 0, color: alpha(M.zeroLine, 0.5), ...dashed })
        const ml = c.addSeries(LineSeries, { ...base, color: String(C.macdLine), lineWidth: 1, priceFormat: fmt }, pane)
        const sl = c.addSeries(LineSeries, { ...base, color: String(C.signalLine), lineWidth: 1, priceFormat: fmt }, pane)
        L.osc.set('macd', [hist, ml, sl])
      }
      c.panes()[pane]?.setStretchFactor(0.28) // each oscillator about a quarter of the price pane, like TradingView's default
    })
  }, [paneKey, JSON.stringify([indCfg.rsi, indCfg.macd]), shift, env, tz])

  // ── volume on or off ──
  useEffect(() => {
    const L = layers.current
    if (!L) return
    L.volume.applyOptions({ visible: volumeOn && indShown('volume') })
    const V = cfg('volume')
    L.volMa.applyOptions({ visible: volumeOn && indShown('volume') && V.maShow === true, color: String(V.maColor) })
    L.chart.priceScale('right').applyOptions({ scaleMargins: { top: 0.08, bottom: volumeOn ? 0.2 : 0.08 } })
  }, [volumeOn, visKey, cfgKey, shift, env, tz])

  // ── indicator lines to match the menu ──
  useEffect(() => {
    const L = layers.current
    if (!L) return
    const want = indKey ? indKey.split(',') : []
    for (const d of INDICATORS) {
      const have = L.inds.get(d.id)
      if (want.includes(d.id) && !have) {
        L.inds.set(d.id, L.chart.addSeries(LineSeries, { color: cssVar(d.color), lineWidth: 1, priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false }))
      } else if (!want.includes(d.id) && have) {
        L.chart.removeSeries(have)
        L.inds.delete(d.id)
      }
    }
  }, [indKey, shift, env, tz])

  // ── data: replace series data, keep the view for the same symbol and timeframe ──
  useEffect(() => {
    const L = layers.current
    if (!L?.main) return
    const c = L.chart
    if (!candles) {
      if (q.error) {
        L.main.setData([]); L.volume.setData([]); L.volMa.setData([]); L.inds.forEach((s) => s.setData([])); L.cmp.forEach((s) => s.setData([])); L.osc.forEach((l) => l.forEach((x) => x.setData([])))
        shown.current = null
      }
      return
    }
    const prev = shown.current
    const same = prev?.key === key
    const view = same ? c.timeScale().getVisibleLogicalRange() : null
    const t = (b: Candle) => shift(b.t) as UTCTimestamp
    const dec = candles.length ? priceDecimals(symbol, candles[candles.length - 1].c) : 2
    decRef.current = dec
    shown.current = { key, symbol, candles } // set before the data: the primitive reads it when the chart repaints
    L.main.applyOptions({ priceFormat: { type: 'price', precision: dec, minMove: 1 / 10 ** dec } })
    c.applyOptions({ localization: { priceFormatter: (p: number) => fmtNum(p, dec) } }) // thousands separators, real minus
    if (type === 'candles' || type === 'bars') {
      (L.main as ISeriesApi<'Candlestick'>).setData(candles.map((b) => ({ time: t(b), open: b.o, high: b.h, low: b.l, close: b.c })))
    } else {
      (L.main as ISeriesApi<'Line'>).setData(candles.map((b) => ({ time: t(b), value: b.c })))
      if (type === 'baseline') {
        const mid = (Math.min(...candles.map((b) => b.l)) + Math.max(...candles.map((b) => b.h))) / 2 // TradingView's default: the middle of the range
        ;(L.main as ISeriesApi<'Baseline'>).applyOptions({ baseValue: { type: 'price', price: mid } })
      }
    }
    const V = cfg('volume'), up = String(V.up) || cssVar('--chart-up-vol'), dn = String(V.down) || cssVar('--chart-down-vol')
    // TradingView's Vol: a bar is up when it closed at or above its open, or (setting) above the previous close
    L.volume.setData(candles.map((b, i) => ({ time: t(b), value: b.v, color: (V.prevClose === true && i > 0 ? b.c >= candles[i - 1].c : b.c >= b.o) ? up : dn })))
    const vma = smaSeries(candles.map((b) => b.v), Number(V.maLength) || 20)
    L.volMa.setData(candles.flatMap((b, i) => (vma[i] === null ? [] : [{ time: t(b), value: vma[i]! }])))
    const line = (vals: (number | null)[]) => candles.flatMap((b, i) => (vals[i] === null ? [] : [{ time: t(b), value: vals[i]! }]))
    L.cmp.forEach((s, sym) => s.setData(line(closesAt(candles, cmpBars[candleKey(sym, tf)] ?? []))))
    const rsiS = L.osc.get('rsi')
    if (rsiS && oscVals.rsi) { rsiS[0].setData(line(oscVals.rsi)); rsiS[1]?.setData(line(oscVals.rsiMa ?? [])) }
    const macdS = L.osc.get('macd'), m = oscVals.macd
    if (macdS && m) {
      const H = TV_DEFAULTS.macd.hist
      ;(macdS[0] as ISeriesApi<'Histogram'>).setData(candles.flatMap((b, i) => {
        const k = histColor(m.hist, i)
        return m.hist[i] === null || !k ? [] : [{ time: t(b), value: m.hist[i]!, color: H[k] }]
      }))
      macdS[1].setData(line(m.macd))
      macdS[2].setData(line(m.signal))
    }
    for (const d of INDICATORS) {
      const s = L.inds.get(d.id), vals = indVals[d.id]
      if (s && vals) s.setData(candles.flatMap((b, i) => (vals[i] === null ? [] : [{ time: t(b), value: vals[i]! }])))
    }
    const pending = getUi().pendingRange
    if (pending && pending.key === key) {
      setUi({ pendingRange: null })
      const note = chartHandle.current?.showRange(pending.span)
      if (note) toast(note)
    } else if (view && prev && prev.candles.length) {
      c.timeScale().setVisibleLogicalRange(keepView(prev.candles, candles, view))
    } else {
      c.timeScale().resetTimeScale()
      c.priceScale('right').applyOptions({ autoScale: true })
      setUi({ scale: { ...getUi().scale, auto: true } }) // another symbol or interval fits itself again, and the Auto button says so
    }
    L.prim.update()
  }, [candles, key, symbol, shift, gen, type, indKey, indVals, oscVals, paneKey, cfgKey, cmpKey, cmpBars, q.error])

  // ── horizontal lines are price lines; trend lines and the box repaint on every drawing change ──
  const loaded = !!candles
  useEffect(() => {
    const L = layers.current
    if (!L?.main) return
    const main = L.main
    const text1 = cssVar('--text-1'), bg = cssVar('--chart-bg')
    const sync = () => {
      const s = draw.get()
      const want = s.hidden || !loaded ? [] : drawingsOf(s, symRef.current).flatMap((d) => (d.kind === 'hline' && isShown(d, tf) ? [d] : []))
      for (const [id, line] of L.hlines) {
        if (!want.some((d) => d.id === id)) { main.removePriceLine(line); L.hlines.delete(id) }
      }
      for (const d of want) {
        const o = hlineOptions(d.p, styleOf(d), s.selected === d.id, bg, text1) // its own style, like TradingView's
        const have = L.hlines.get(d.id)
        if (have) have.applyOptions(o)
        else L.hlines.set(d.id, main.createPriceLine(o))
      }
      L.prim.update()
    }
    sync()
    return draw.subscribe(sync)
  }, [symbol, gen, tf, loaded])

  useEffect(() => { resetTransient(); closePlus() }, [symbol, closePlus]) // the "+" menu holds the old symbol's price

  // the plan's box follows the plan draft
  const plan = useStore((st) => planFor(st, symbol))
  useEffect(() => { layers.current?.prim.update() }, [plan, gen, symbol])
  // and is saved by time as soon as it shows, so every timeframe draws it in the same place and length. Its 12 bars are the
  // Chart screen's: Home shows this chart on its own timeframe and opens first, so it loads that timeframe's bars for this.
  const planBox = draw.use((s) => s.boxes[symbol])
  const chartTf = useStore((st) => st.tf)
  const place = !!boxLevels(plan) && unplaced(planBox, plan.entry)
  const placeq = useQuery<Candles>(place && tf !== chartTf ? candleKey(symbol, chartTf) : null, () => loadCandles(symbol, chartTf))
  const placeOn = tf === chartTf ? candles : placeq.data?.candles
  useEffect(() => { if (place && placeOn?.length) pinBox(symbol, placeOn, plan.entry) }, [place, placeOn, plan, symbol])

  // ── the shown backtest's trades as markers ──
  const evidence = useUi((u) => u.evidence)
  const showTrades = useUi((u) => u.showTrades)
  const tradesHere = evidence && evidence.symbol === symbol && evidence.tf === tf ? evidence.trades : null
  useEffect(() => {
    const m = layers.current?.markers
    if (!m) return
    if (!showTrades || !tradesHere || !candles?.length) { m.setMarkers([]); return }
    const up = cssVar('--up'), dn = cssVar('--down'), text1 = cssVar('--text-1')
    const first = candles[0].t
    const at = (time: number) => shift(candles[barAt(candles, time)].t) as UTCTimestamp
    const marks: SeriesMarker<Time>[] = tradesHere
      .filter((tr) => tr.exit_time >= first)
      .flatMap((tr) => {
        const long = tr.side === 'long'
        const entry: SeriesMarker<Time>[] = tr.entry_time >= first
          ? [{ time: at(tr.entry_time), position: long ? 'belowBar' : 'aboveBar', shape: long ? 'arrowUp' : 'arrowDown', color: text1 }]
          : []
        const exit: SeriesMarker<Time> = { time: at(tr.exit_time), position: long ? 'aboveBar' : 'belowBar', shape: 'circle', color: tr.r > 0 ? up : dn, text: fmtSigned(tr.r, 1) + 'R' }
        return [...entry, exit]
      })
      .sort((a, b) => (a.time as number) - (b.time as number))
    m.setMarkers(marks)
  }, [showTrades, tradesHere, candles, shift, gen])

  // ── legend: the crosshair's bar, or the last one ──
  const n = candles?.length ?? 0
  const index = hover !== null && hover >= 0 && hover < n ? hover : n - 1
  const inView = tradesHere ? tradesHere.filter((tr) => n && tr.exit_time >= candles![0].t).length : 0

  const failed = !candles && q.error
  const empty = candles && candles.length === 0
  return (
    <div className="pc" data-tool={tool}>
      <div ref={box} className="pc-canvas" data-dim={!candles && !failed && shown.current !== null} />
      {/* not in replay: the buttons would act on today's position from a past bar */}
      {paperPos && layers.current && candles && replayAt === null && !replayPicking && !drawHidden && (
        <PaperLines key={paperPos.id} layer={layers.current.paper} pos={paperPos} last={allCandles?.at(-1)?.c ?? null} dec={decRef.current} />
      )}
      {/* TradingView's "+" beside the price axis at the crosshair: alert or horizontal line at that price (no orders: paper only) */}
      {plus && candles && (
        <button type="button" className="pc-plus" style={{ top: plus.y - 11, right: (layers.current?.chart.priceScale('right').width() ?? 60) + 4 }}
          onMouseEnter={() => { plusHover.current = true }} onMouseLeave={() => { plusHover.current = false }}
          onClick={() => { const price = layers.current?.main?.coordinateToPrice(plus.y); if (price != null) setPlusMenu({ y: plus.y, price }) }} aria-label={`Actions at ${fmtNum(plus.price, decRef.current)}`} title="Add alert or horizontal line here">
          <Plus size={14} strokeWidth={2} />
        </button>
      )}
      {plusShown && lastPlus.current && <PlusMenu at={lastPlus.current} symbol={symbol} dec={decRef.current} right={(layers.current?.chart.priceScale('right').width() ?? 60) + 4} leaving={plusShown === 'leaving'} onClose={closePlus} />}
      {candles && n > 0 && (
        <Legend meta={meta} symbol={symbol} tf={tf} candles={candles} index={index} volumeOn={volumeOn} inverted={scale.invert}
          lines={indIds.map((id) => { const d = INDICATORS.find((x) => x.id === id); return { id, values: indVals[id] ?? [], label: `${d?.kind === 'sma' ? 'SMA' : 'EMA'} ${cfg(id).length}`, color: String(cfg(id).color) || undefined } })}
          overlays={[
            ...(dfp.on ? [{ id: 'dfp' as const, label: dfp.statusInputs ? `Delta Flow Profile ${dfp.lookback} ${dfp.rows} ${dfp.width} ${dfp.offset}` : 'Delta Flow Profile' }] : []),
            ...(vp.on ? [{ id: 'vp' as const, label: `Volume Profile Fixed Range${vp.statusInputs ? ` ${vp.bars} ${vp.rows} ${vp.va}` : ''}` }] : []),
            ...(smcOpts.on ? [{ id: 'smc' as const, label: `Smart Money Concepts ${smcOpts.mode} ${smcOpts.style} ${smcOpts.swingLength}` }] : []),
            ...(structure ? [{ id: 'structure' as const, label: smq.error ? `Structure map: ${smq.error.message}` : `Structure map: ${STRUCTURE_LAYERS.filter((l) => !structOff.includes(l.id)).map((l) => l.short).join(', ') || 'every layer off'}` }] : []),
          ]}
          osc={[
            ...(oscVals.rsi ? (() => { const R = cfg('rsi'); return [{ id: 'rsi', label: `RSI ${R.length} close${R.maType !== 'None' ? ` ${R.maType} ${R.maLength}` : ''}`, parts: [{ color: String(R.line), values: oscVals.rsi! }, ...(oscVals.rsiMa ? [{ color: String(R.ma), values: oscVals.rsiMa }] : [])] }] })() : []),
            ...(oscVals.macd ? (() => { const M = cfg('macd'), m = oscVals.macd!; return [{ id: 'macd', label: `MACD ${M.fast} ${M.slow} close ${M.signal}`, parts: [
              { color: TV_DEFAULTS.macd.hist.upRising, values: m.hist }, { color: String(M.macdLine), values: m.macd },
              { color: String(M.signalLine), values: m.signal }] }] })() : []),
          ]}>
          {tradesHere && (
            <button type="button" className="pc-toggle" aria-pressed={showTrades} onClick={() => setUi({ showTrades: !showTrades })}
              title={`Marks the entries and exits of the saved backtest shown in the evidence panel (${inView} trades overlap the loaded bars)`}>
              {showTrades ? 'Hide trades' : 'Show trades'}
            </button>
          )}
          {q.error && <span className="mute">Not refreshed: {q.error.message}</span>}
        </Legend>
      )}
      {/* after a switch the old bars stay dimmed; the line shows only if the new ones take over a second (chart.css) */}
      {!candles && !failed && (
        <p className="pc-wait mute" role="status" data-late={shown.current !== null}>Loading {tickerOf(symbol)} {tf} bars…</p>
      )}
      {failed && (
        <div className="pc-over arrive-fade">
          <Notice title={`${tickerOf(symbol)} ${tf} bars didn't load`} action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>
            {q.error!.message}
          </Notice>
        </div>
      )}
      {empty && allCandles?.length ? (
        <div className="pc-over arrive-fade">
          <Notice title={`Replay is before the loaded ${tf} bars`} action={<button type="button" className="btn btn-quiet btn-sm" onClick={exitReplay}>Leave replay</button>}>
            They start on {fmtDate(allCandles[0].t, tz)}. Press Forward or Play to begin there, or pick a longer timeframe.
          </Notice>
        </div>
      ) : empty && (
        <div className="pc-over arrive-fade">
          <Notice title={`No ${tf} bars for ${symbol}`}>The data source returned nothing for this timeframe. Try a longer timeframe, or check the symbol.</Notice>
        </div>
      )}
    </div>
  )
}

export const PriceChart = memo(PriceChartImpl)
