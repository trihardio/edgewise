// The brief's read-only candle chart: candles, MA20, MA50 and MA200, labelled price lines, an optional next-session
// band and the computed drawings (chart/tvdrawings.ts: level rays, Fibonacci, trend lines, structure, patterns,
// position boxes). With `controls` it gets a switch per drawing layer (shared by every brief chart, saved) and a
// history range. Nothing here can be dragged or edited and nothing places an order. Colours are tokens (cssVar); the time axis is UTC because
// daily bars are stamped 00:00 UTC of their session.
import {
  CandlestickSeries, createChart, CrosshairMode, LineSeries, LineStyle,
  type IChartApi, type IPrimitivePaneRenderer, type IPrimitivePaneView, type ISeriesApi, type ISeriesPrimitive,
  type Logical, type SeriesAttachedParameter, type SeriesType, type Time,
} from 'lightweight-charts'
import { useEffect, useMemo, useRef, useState } from 'react'
import type { BriefCandle, Candle, TvShape } from '../api'
import { TvPrimitive } from '../chart/tvdrawings'
import { cssVar } from '../components/PriceChart'
import { fmtNum, priceDecimals } from '../lib/format'
import { setState, useStore } from '../lib/store'

export interface BriefLine { price: number; title: string; color: string }
/** A shaded price band from the last bar to the right edge of the pane. `color` is a resolved colour, `alpha` its fill. */
export interface BriefBand { low: number; high: number; label: string; color: string; alpha: number; above?: boolean } // `above`: label sits over the top edge, so nested bands do not overprint

interface Props {
  candles: BriefCandle[]
  ma20: (number | null)[]
  ma50: (number | null)[]
  ma200?: (number | null)[]
  shapes: Shape[]
  tick: number | null
  symbol: string
  height?: number
  extraLines?: BriefLine[]
  bands?: BriefBand[]
  decimals?: number // overrides the symbol's usual precision (the index prints two places)
  visible?: number // open on the last N bars (default: all); the price scale fits what is shown
  controls?: boolean // show the drawing-layer switches and the history range above the chart
  rightBars?: number // empty bars after the last one (default: room for the position box or band)
  timeVisible?: boolean // intraday bars: print the time on the axis
  label: string
}

type Shape = TvShape & { layer?: string }
const LAYERS = [['levels', 'Levels'], ['structure', 'Structure'], ['trend', 'Trend lines'], ['fib', 'Fibonacci'], ['patterns', 'Patterns']] as const
const SPANS = [['3M', 63], ['6M', 125], ['1Y', 250], ['3Y', 750], ['10Y', 2500], ['All', 0]] as const // bars shown; 0 = every bar

const RIGHT_BARS = 14 // room after the last bar: position boxes and the next-session band sit there
// a position box prints its target and stop labels centred on itself, about 85px either side: give it room so they are not cut
const BOX_BARS = 24

class BandPrimitive implements ISeriesPrimitive<Time> {
  private chart: IChartApi | null = null
  private series: ISeriesApi<SeriesType> | null = null
  private request: (() => void) | null = null
  private bands: BriefBand[] = []
  private from = 0
  private readonly view: IPrimitivePaneView

  constructor() {
    const self = this
    this.view = { zOrder: () => 'bottom', renderer: () => ({ draw: (t) => self.paint(t) } satisfies IPrimitivePaneRenderer) }
  }

  attached(p: SeriesAttachedParameter<Time>) { this.chart = p.chart as IChartApi; this.series = p.series; this.request = p.requestUpdate }
  detached() { this.chart = null; this.series = null; this.request = null }
  updateAllViews() {}
  paneViews() { return [this.view] }
  set(bands: BriefBand[], from: number) { this.bands = bands; this.from = from; this.request?.() }

  private paint(target: Parameters<IPrimitivePaneRenderer['draw']>[0]) {
    const chart = this.chart, series = this.series
    if (!chart || !series || !this.bands.length) return
    target.useMediaCoordinateSpace(({ context: ctx, mediaSize: { width: W } }) => {
      const x0 = chart.timeScale().logicalToCoordinate(this.from as Logical)
      if (x0 === null) return
      ctx.save()
      ctx.font = '11px -apple-system, BlinkMacSystemFont, "Trebuchet MS", Roboto, sans-serif'
      ctx.textBaseline = 'middle'
      for (const b of this.bands) {
        const yH = series.priceToCoordinate(b.high), yL = series.priceToCoordinate(b.low)
        if (yH === null || yL === null) continue
        ctx.globalAlpha = b.alpha
        ctx.fillStyle = b.color
        ctx.fillRect(x0, yH, W - x0, yL - yH)
        ctx.globalAlpha = 1
        ctx.strokeStyle = b.color
        ctx.lineWidth = 1
        ctx.setLineDash([4, 3])
        ctx.beginPath()
        ctx.moveTo(x0, yH); ctx.lineTo(W, yH); ctx.moveTo(x0, yL); ctx.lineTo(W, yL)
        ctx.stroke()
        ctx.setLineDash([])
        ctx.fillStyle = b.color
        ctx.textAlign = 'left'
        ctx.fillText(b.label, x0 + 4, b.above ? yH - 7 : yH + 9)
      }
      ctx.restore()
    })
  }
}

/** Every price a drawing needs on screen, so the scale never clips a position box or a pattern point. */
function shapePrices(shapes: TvShape[], tick: number | null): number[] {
  const out: number[] = []
  for (const s of shapes) {
    if (s.props?.visible === false) continue
    const risk = s.tool === 'LineToolRiskRewardLong' || s.tool === 'LineToolRiskRewardShort'
    if (!risk) { for (const p of s.points) out.push(p.price); continue }
    const entry = s.points[0]?.price
    if (entry === undefined) continue
    out.push(entry)
    const sgn = s.tool === 'LineToolRiskRewardLong' ? 1 : -1
    const stop = Number(s.props.stopLevel), profit = Number(s.props.profitLevel)
    if (tick && Number.isFinite(stop)) out.push(entry - sgn * stop * tick)
    if (tick && Number.isFinite(profit)) out.push(entry + sgn * profit * tick)
  }
  return out.filter(Number.isFinite)
}

export function BriefChart({ candles, ma20, ma50, ma200, shapes, tick, symbol, height = 300, extraLines, bands, decimals, visible, controls = false, rightBars, timeVisible = false, label }: Props) {
  const box = useRef<HTMLDivElement>(null)
  const off = useStore((s) => s.briefOff)
  const [span, setSpan] = useState(visible ?? 0)
  const shown = useMemo(() => shapes.filter((s) => !s.layer || !off.includes(s.layer)), [shapes, off])
  // the chart is built once per data set; a layer or range switch only updates it, so the scroll position stays
  const live = useRef<{ chart: IChartApi; prim: TvPrimitive | null; fit: (span: number) => void } | null>(null)
  const now = useRef({ shown, span })
  now.current = { shown, span }

  useEffect(() => {
    const el = box.current
    if (!el || !candles.length) return
    const bars: Candle[] = candles.map((b) => ({ ...b, v: b.v ?? 0 }))
    const n = bars.length
    const right = rightBars ?? (shapes.some((s) => s.tool.startsWith('LineToolRiskReward')) ? BOX_BARS : RIGHT_BARS)
    const dec = decimals ?? priceDecimals(symbol, bars[n - 1].c)
    const line = cssVar('--line'), text = cssVar('--chart-scale-text')
    const chart = createChart(el, {
      autoSize: true,
      layout: { background: { color: cssVar('--chart-bg') }, textColor: text, fontFamily: cssVar('--font'), fontSize: 11 },
      grid: { vertLines: { color: cssVar('--chart-grid') }, horzLines: { color: cssVar('--chart-grid') } },
      rightPriceScale: { borderColor: line, scaleMargins: { top: 0.08, bottom: 0.08 } },
      timeScale: { borderColor: line, timeVisible, rightOffset: right },
      crosshair: { mode: CrosshairMode.Normal },
      localization: { priceFormatter: (p: number) => fmtNum(p, dec) },
      // a page of charts must stay scrollable: the wheel and vertical touch drags belong to the page
      handleScale: { mouseWheel: false, pinch: false },
      handleScroll: { mouseWheel: false, vertTouchDrag: false },
    })
    const up = cssVar('--chart-up'), dn = cssVar('--chart-down')
    // only levels and position boxes hold the price scale: a trend line anchored years back must not squash the candles
    const wanted = [...shapePrices(shapes.filter((s) => !s.layer || s.layer === 'levels'), tick), ...(extraLines ?? []).map((l) => l.price), ...(bands ?? []).flatMap((b) => [b.low, b.high])]
    const series = chart.addSeries(CandlestickSeries, {
      upColor: up, downColor: dn, borderUpColor: up, borderDownColor: dn, wickUpColor: up, wickDownColor: dn,
      priceFormat: { type: 'price', precision: dec, minMove: 1 / 10 ** dec },
      // keep every drawing, level and band on screen, even one far from the recent bars
      autoscaleInfoProvider: (base: () => { priceRange: { minValue: number; maxValue: number } } | null) => {
        const r = base()
        if (!r || !wanted.length) return r
        return { ...r, priceRange: { minValue: Math.min(r.priceRange.minValue, ...wanted), maxValue: Math.max(r.priceRange.maxValue, ...wanted) } }
      },
    })
    series.setData(bars.map((b) => ({ time: b.t as never, open: b.o, high: b.h, low: b.l, close: b.c })))

    const ma = (values: (number | null)[], colour: string, loose = false) => { // loose: a far-off average must not squash the candles
      const s = chart.addSeries(LineSeries, { color: colour, lineWidth: 1, lastValueVisible: false, priceLineVisible: false, crosshairMarkerVisible: false, ...(loose ? { autoscaleInfoProvider: () => null } : {}) })
      s.setData(bars.flatMap((b, i) => (values[i] === null || values[i] === undefined ? [] : [{ time: b.t as never, value: values[i] as number }])))
    }
    ma(ma20, cssVar('--ind-2'))
    ma(ma50, cssVar('--ind-3'))
    if (ma200) ma(ma200, cssVar('--ind-4'), true)

    for (const l of extraLines ?? []) {
      series.createPriceLine({ price: l.price, title: l.title, color: l.color, lineWidth: 1, lineStyle: LineStyle.Dotted, axisLabelVisible: true })
    }
    if (bands?.length) {
      const bp = new BandPrimitive()
      series.attachPrimitive(bp)
      bp.set(bands, n - 1)
    }
    let prim: TvPrimitive | null = null
    if (shapes.length) {
      prim = new TvPrimitive(() => bars)
      series.attachPrimitive(prim)
      prim.set(now.current.shown, tick)
    }
    const fit = (s: number) => chart.timeScale().setVisibleLogicalRange({ from: s ? Math.max(-1, n - s) : -1, to: n - 1 + right })
    fit(now.current.span)
    live.current = { chart, prim, fit }
    return () => { live.current = null; chart.remove() }
  }, [candles, ma20, ma50, ma200, shapes, tick, symbol, extraLines, bands, decimals, rightBars, timeVisible])

  useEffect(() => { live.current?.prim?.set(shown, tick) }, [shown, tick])
  useEffect(() => { live.current?.fit(span) }, [span])

  const layers = LAYERS.filter(([id]) => shapes.some((s) => s.layer === id))
  return (
    <>
      {controls && (
        <div className="bf-chart-bar">
          <div className="seg" role="group" aria-label="Chart drawings">
            {layers.map(([id, name]) => (
              <button key={id} type="button" aria-pressed={!off.includes(id)}
                onClick={() => setState((s) => ({ briefOff: s.briefOff.includes(id) ? s.briefOff.filter((x) => x !== id) : [...s.briefOff, id] }))}>{name}</button>
            ))}
          </div>
          <div className="seg" role="group" aria-label="Chart history">
            {SPANS.filter(([, n]) => n < candles.length).map(([name, n]) => (
              <button key={name} type="button" aria-pressed={span === n} onClick={() => setSpan(n)}>{name}</button>
            ))}
          </div>
        </div>
      )}
      <div ref={box} className="bf-chart" style={{ height }} role="img" aria-label={label} />
    </>
  )
}
