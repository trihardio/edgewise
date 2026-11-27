// The chart pane on Lightweight Charts v5: price series (candles, bars, line, area, baseline), volume, indicators,
// the trader's drawings and the plan's position box, and the shown backtest's trades.
// The chart is created once; the price series is swapped when the chart type changes; data refreshes only replace data.
import {
  AreaSeries, BarSeries, BaselineSeries, CandlestickSeries, createChart, createSeriesMarkers, CrosshairMode, HistogramSeries,
  LineSeries, LineStyle, PriceScaleMode, TickMarkType,
  type IChartApi, type IPriceLine, type ISeriesApi, type ISeriesMarkersPluginApi, type SeriesMarker, type SeriesType, type Time, type UTCTimestamp,
} from 'lightweight-charts'
import { memo, useEffect, useMemo, useRef, useState } from 'react'
import { api, useQuery, type Candle, type Candles, type Meta, type TvDrawings } from '../api'
import { draw, drawingsOf, isShown, resetTransient, styleOf } from '../chart/drawings'
import { hlineOptions } from '../chart/drawstyle'
import { barAt } from '../chart/geometry'
import { attachInput } from '../chart/input'
import { Legend } from '../chart/Legend'
import { BandFill } from '../chart/bandfill'
import { DeltaFlowPrimitive } from '../chart/deltaflow'
import { histColor, macd as macdOf, rsi as rsiOf, TV_DEFAULTS } from '../chart/oscillators'
import { INDICATORS, prefs, rangeKey, type ChartType, type PaneId } from '../chart/prefs'
import { SmcPrimitive } from '../chart/smc'
import { VolumeProfilePrimitive } from '../chart/volprofile'
import { DrawingsPrimitive, readPalette, type Env } from '../chart/primitive'
import { TvPrimitive } from '../chart/tvdrawings'
import { chartHandle, candleKey, getUi, joinBars, loadCandles, loadOlder, setUi, toast, useUi, venueOf } from '../chart/state'
import { fmtDate, fmtNum, fmtSigned, priceDecimals, tickerOf } from '../lib/format'
import { getState, planFor, useStore } from '../lib/store'
import { Notice } from './ui'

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
  const up = cssVar('--chart-up'), dn = cssVar('--chart-down'), accent = cssVar('--accent')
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

interface Layers {
  chart: IChartApi
  main: ISeriesApi<SeriesType> | null
  volume: ISeriesApi<'Histogram'>
  inds: Map<string, ISeriesApi<'Line'>>
  markers: ISeriesMarkersPluginApi<Time> | null
  prim: DrawingsPrimitive
  tv: TvPrimitive // the drawings copied from TradingView, read-only, under the trader's own
  dfp: DeltaFlowPrimitive // the Delta Flow Profile, under the candles
  vp: VolumeProfilePrimitive // Volume Profile / Fixed Range
  smc: SmcPrimitive // Smart Money Concepts after LuxAlgo
  osc: Map<PaneId, ISeriesApi<SeriesType>[]> // RSI and MACD, each in its own pane under the price
  hlines: Map<string, IPriceLine>
}

function PriceChartImpl({ meta, symbol, tf }: { meta: Meta; symbol: string; tf: string }) {
  const key = candleKey(symbol, tf)
  const q = useQuery<Candles>(key, () => loadCandles(symbol, tf), 30_000)
  const tvq = useQuery<TvDrawings>('tv:' + symbol, () => api.tvDrawings(symbol))
  const live = q.data?.candles
  // older bars loaded by scrolling left stay for this symbol and timeframe; each live refresh joins onto their end.
  // Adjusted during render (React's "storing information from previous renders"), so no frame shows the bare window.
  const [hist, setHist] = useState<{ key: string; live?: Candle[]; bars: Candle[]; done: boolean }>({ key: '', bars: [], done: false })
  if (live && (hist.key !== key || hist.live !== live)) {
    const same = hist.key === key
    setHist({ key, live, bars: same ? joinBars(hist.bars, live) : live, done: same && hist.done })
  }
  const candles = hist.key === key && hist.live === live ? hist.bars : live
  const tz = meta.display_timezone
  const shift = useMemo(() => zoneShift(tz), [tz])

  const type = prefs.use((p) => p.type)
  const volumeOn = prefs.use((p) => p.volume)
  const indIds = prefs.use((p) => p.indicators)
  const dfp = prefs.use((p) => p.dfp)
  const vp = prefs.use((p) => p.vp)
  const smcOpts = prefs.use((p) => p.smc)
  const range = prefs.use((p) => p.ranges[rangeKey(symbol, tf)]) ?? null // the picked candles the profiles count
  const paneIds = prefs.use((p) => p.panes)
  const paneKey = paneIds.join(',')
  const indKey = indIds.join(',')
  const tool = draw.use((s) => s.tool)
  const scale = useUi((u) => u.scale)

  const box = useRef<HTMLDivElement>(null)
  const layers = useRef<Layers | null>(null)
  const shown = useRef<{ key: string; candles: Candle[] } | null>(null) // what the chart is drawing now
  const symRef = useRef(symbol); symRef.current = symbol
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
    loadOlder(symbol, tf, candles[0].t)
      .then((r) => setHist((h) => {
        if (h.key !== key) return h // switched symbol or timeframe meanwhile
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
    for (const d of INDICATORS) if (indKey.split(',').includes(d.id)) out[d.id] = (d.kind === 'ema' ? ema : sma)(closes, d.n)
    return out
  }, [closes, indKey])
  const oscVals = useMemo(() => ({
    rsi: paneKey.includes('rsi') ? rsiOf(closes, TV_DEFAULTS.rsi.length) : null,
    macd: paneKey.includes('macd') ? macdOf(closes, TV_DEFAULTS.macd.fast, TV_DEFAULTS.macd.slow, TV_DEFAULTS.macd.signal) : null,
  }), [closes, paneKey])

  const env = useMemo<Env>(() => ({
    candles: () => shown.current?.candles ?? [],
    symbol: () => symRef.current,
    decimals: () => decRef.current,
    plan: () => planFor(getState(), symRef.current),
  }), [])

  // ── create once ──
  useEffect(() => {
    const el = box.current!
    const text2 = cssVar('--chart-scale-text'), line = cssVar('--line'), grid = cssVar('--chart-grid'), mute = cssVar('--chart-crosshair'), font = cssVar('--font-num')
    const utc = (o: Intl.DateTimeFormatOptions) => new Intl.DateTimeFormat('en-GB', { timeZone: 'UTC', ...o })
    const fYear = utc({ year: 'numeric' }), fMonth = utc({ month: 'short' }), fDay = utc({ day: 'numeric', month: 'short' })
    const fTime = utc({ hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })
    const fFull = utc({ day: '2-digit', month: 'short', year: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })
    const cross = { color: mute, style: LineStyle.Dashed, width: 1 as const, labelBackgroundColor: cssVar('--active') }
    const c = createChart(el, {
      autoSize: true, // the library's own ResizeObserver on the pane
      layout: { background: { color: cssVar('--chart-bg') }, textColor: text2, fontFamily: font, fontSize: 12 },
      grid: { vertLines: { color: grid, style: LineStyle.Solid }, horzLines: { color: grid, style: LineStyle.Solid } },
      rightPriceScale: { borderColor: line, scaleMargins: { top: 0.08, bottom: 0.2 } },
      timeScale: {
        borderColor: line, timeVisible: true, secondsVisible: false, rightOffset: 8,
        tickMarkFormatter: (t: Time, type: TickMarkType) => {
          const d = new Date((t as number) * 1000)
          return type === TickMarkType.Year ? fYear.format(d) : type === TickMarkType.Month ? fMonth.format(d)
            : type === TickMarkType.DayOfMonth ? fDay.format(d) : fTime.format(d)
        },
      },
      localization: { locale: 'en-GB', timeFormatter: (t: Time) => fFull.format(new Date((t as number) * 1000)) },
      crosshair: { mode: CrosshairMode.Normal, vertLine: cross, horzLine: cross },
    })
    // volume sits in the bottom 20% on its own scale, drawn first so candles and lines stay on top
    const volume = c.addSeries(HistogramSeries, { priceFormat: { type: 'volume' }, priceScaleId: '', lastValueVisible: false, priceLineVisible: false })
    volume.priceScale().applyOptions({ scaleMargins: { top: 0.8, bottom: 0 } })
    const L: Layers = { chart: c, main: null, volume, inds: new Map(), markers: null, prim: new DrawingsPrimitive(env, readPalette(cssVar)), tv: new TvPrimitive(() => env.candles()), dfp: new DeltaFlowPrimitive(() => env.candles(), { text: cssVar('--text-1'), up: cssVar('--up'), down: cssVar('--down'), accent: cssVar('--accent') }), vp: new VolumeProfilePrimitive(() => env.candles()), smc: new SmcPrimitive(() => env.candles()), osc: new Map(), hlines: new Map() }
    layers.current = L
    document.fonts.ready.then(() => layers.current?.chart.applyOptions({ layout: { fontFamily: font } }))

    c.subscribeCrosshairMove((p) => setHover(p.logical === undefined || p.point === undefined ? null : Math.round(p.logical)))
    c.timeScale().subscribeVisibleLogicalRangeChange((r) => { if (r && r.from < 50) wantOlder.current() })

    const ts = () => c.timeScale()
    const right = () => c.priceScale('right')
    const syncScale = () => {
      const o = right().options()
      const next = { log: o.mode === PriceScaleMode.Logarithmic, percent: o.mode === PriceScaleMode.Percentage, invert: o.invertScale, auto: o.autoScale }
      const cur = getUi().scale
      if (cur.log !== next.log || cur.percent !== next.percent || cur.invert !== next.invert || cur.auto !== next.auto) setUi({ scale: next })
    }
    // dragging or wheeling the price axis turns autoscale off inside the library, with no event: look again afterwards
    const lookAgain = () => requestAnimationFrame(syncScale)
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
      bounds: () => {
        const data = shown.current?.candles
        return data?.length ? { first: shift(data[0].t), last: shift(data[data.length - 1].t) } : null
      },
      showRange: (span: number | 'all') => {
        const data = shown.current?.candles
        if (!data?.length) return 'There are no bars loaded yet.'
        if (span === 'all') { ts().fitContent(); return null }
        const from = data.findIndex((b) => b.t >= data[data.length - 1].t - span)
        ts().setVisibleLogicalRange({ from: Math.max(0, from) - 0.5, to: data.length - 1 + 8 })
        return data[0].t > data[data.length - 1].t - span
          ? `Only ${data.length} bars are loaded, from ${fmtDate(data[0].t, tz)}. Scroll left to load older bars.`
          : null
      },
    }
    chartHandle.current = handle
    const detachInput = attachInput({ el, chart: c, series: () => L.main, prim: L.prim, candles: env.candles, symbol: env.symbol })
    return () => {
      detachInput()
      el.removeEventListener('mouseup', lookAgain)
      el.removeEventListener('wheel', lookAgain)
      el.removeEventListener('dblclick', lookAgain)
      chartHandle.current = null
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
    main.attachPrimitive(L.vp)
    main.attachPrimitive(L.smc)
    main.attachPrimitive(L.dfp)
    main.attachPrimitive(L.tv)
    main.attachPrimitive(L.prim)
    L.markers = createSeriesMarkers(main, [])
    L.main = main
    setGen((g) => g + 1)
  }, [type, shift, env, tz])

  // ── drawings copied from TradingView ──
  useEffect(() => {
    const d = tvq.data?.symbol === symbol ? tvq.data : null
    layers.current?.tv.set(d?.shapes ?? [], d?.mintick ?? null)
  }, [tvq.data, symbol, gen])

  // ── the Delta Flow Profile follows its settings; the candles are read when it paints ──
  useEffect(() => { layers.current?.dfp.set(dfp, range) }, [dfp, range, gen])
  useEffect(() => { layers.current?.vp.set(vp, range) }, [vp, range, gen])
  useEffect(() => { layers.current?.smc.set(smcOpts) }, [smcOpts, gen])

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
        const R = TV_DEFAULTS.rsi
        const line = c.addSeries(LineSeries, {
          ...base, color: R.line, lineWidth: 1, priceFormat: { type: 'price', precision: 2, minMove: 0.01 },
          // TradingView scales the pane to keep the 70 and 30 bands in view
          autoscaleInfoProvider: (orig: () => { priceRange: { minValue: number; maxValue: number } } | null) => {
            const r = orig()
            return r ? { ...r, priceRange: { minValue: Math.min(r.priceRange.minValue, R.bands.lower), maxValue: Math.max(r.priceRange.maxValue, R.bands.upper) } } : r
          },
        }, pane)
        line.createPriceLine({ price: R.bands.upper, color: R.bandLine, ...dashed })
        line.createPriceLine({ price: R.bands.middle, color: alpha(R.bandLine, 0.5), ...dashed })
        line.createPriceLine({ price: R.bands.lower, color: R.bandLine, ...dashed })
        line.attachPrimitive(new BandFill(R.bands.upper, R.bands.lower, R.bandFill))
        L.osc.set('rsi', [line])
      } else {
        const M = TV_DEFAULTS.macd
        const fmt = { type: 'price' as const, precision: Math.max(2, decRef.current), minMove: 1 / 10 ** Math.max(2, decRef.current) }
        const hist = c.addSeries(HistogramSeries, { ...base, priceFormat: fmt }, pane)
        hist.createPriceLine({ price: 0, color: alpha(M.zeroLine, 0.5), ...dashed })
        const ml = c.addSeries(LineSeries, { ...base, color: M.macdLine, lineWidth: 1, priceFormat: fmt }, pane)
        const sl = c.addSeries(LineSeries, { ...base, color: M.signalLine, lineWidth: 1, priceFormat: fmt }, pane)
        L.osc.set('macd', [hist, ml, sl])
      }
      c.panes()[pane]?.setStretchFactor(0.28) // each oscillator about a quarter of the price pane, like TradingView's default
    })
  }, [paneKey, shift, env, tz])

  // ── volume on or off ──
  useEffect(() => {
    const L = layers.current
    if (!L) return
    L.volume.applyOptions({ visible: volumeOn })
    L.chart.priceScale('right').applyOptions({ scaleMargins: { top: 0.08, bottom: volumeOn ? 0.2 : 0.08 } })
  }, [volumeOn, shift, env, tz])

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
        L.main.setData([]); L.volume.setData([]); L.inds.forEach((s) => s.setData([])); L.osc.forEach((l) => l.forEach((x) => x.setData([])))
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
    shown.current = { key, candles } // set before the data: the primitive reads it when the chart repaints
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
    const up = cssVar('--chart-up-vol'), dn = cssVar('--chart-down-vol')
    L.volume.setData(candles.map((b) => ({ time: t(b), value: b.v, color: b.c >= b.o ? up : dn })))
    const line = (vals: (number | null)[]) => candles.flatMap((b, i) => (vals[i] === null ? [] : [{ time: t(b), value: vals[i]! }]))
    const rsiS = L.osc.get('rsi')
    if (rsiS && oscVals.rsi) rsiS[0].setData(line(oscVals.rsi))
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
      // the backend sends a sliding window: move the range by however many bars the window slid
      const anchor = Math.max(0, Math.min(prev.candles.length - 1, Math.floor(view.from)))
      const moved = barAt(candles, prev.candles[anchor].t) - anchor
      c.timeScale().setVisibleLogicalRange({ from: view.from + moved, to: view.to + moved })
    } else {
      c.timeScale().resetTimeScale()
      c.priceScale('right').applyOptions({ autoScale: true })
    }
    L.prim.update()
  }, [candles, key, symbol, shift, gen, type, indKey, indVals, oscVals, paneKey, q.error])

  // ── horizontal lines are price lines; trend lines and the box repaint on every drawing change ──
  useEffect(() => {
    const L = layers.current
    if (!L?.main) return
    const main = L.main
    const text1 = cssVar('--text-1'), bg = cssVar('--chart-bg')
    const sync = () => {
      const s = draw.get()
      const want = s.hidden ? [] : drawingsOf(s, symRef.current).flatMap((d) => (d.kind === 'hline' && isShown(d, tf) ? [d] : []))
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
  }, [symbol, gen, tf])

  useEffect(() => { resetTransient() }, [symbol])

  // the plan's box follows the plan draft
  const plan = useStore((st) => planFor(st, symbol))
  useEffect(() => { layers.current?.prim.update() }, [plan, gen, symbol])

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
      {candles && n > 0 && (
        <Legend meta={meta} symbol={symbol} tf={tf} candles={candles} index={index} volumeOn={volumeOn} inverted={scale.invert}
          lines={indIds.map((id) => ({ id, values: indVals[id] ?? [] }))}
          osc={[
            ...(oscVals.rsi ? [{ id: 'rsi', label: `RSI ${TV_DEFAULTS.rsi.length} close`, parts: [{ color: TV_DEFAULTS.rsi.line, values: oscVals.rsi }] }] : []),
            ...(oscVals.macd ? [{ id: 'macd', label: `MACD ${TV_DEFAULTS.macd.fast} ${TV_DEFAULTS.macd.slow} close ${TV_DEFAULTS.macd.signal}`, parts: [
              { color: TV_DEFAULTS.macd.hist.upRising, values: oscVals.macd.hist }, { color: TV_DEFAULTS.macd.macdLine, values: oscVals.macd.macd },
              { color: TV_DEFAULTS.macd.signalLine, values: oscVals.macd.signal }] }] : []),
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
      {!candles && !failed && shown.current === null && (
        <p className="pc-wait mute" role="status">Loading {tickerOf(symbol)} {tf} bars…</p>
      )}
      {failed && (
        <div className="pc-over">
          <Notice title={`${tickerOf(symbol)} ${tf} bars didn't load`} action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>
            {q.error!.message}
          </Notice>
        </div>
      )}
      {empty && (
        <div className="pc-over">
          <Notice title={`No ${tf} bars for ${symbol}`}>The data source returned nothing for this timeframe. Try a longer timeframe, or check the symbol.</Notice>
        </div>
      )}
    </div>
  )
}

export const PriceChart = memo(PriceChartImpl)
