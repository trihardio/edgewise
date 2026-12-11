// Read-only layer for the drawings copied once from Rassam's TradingView (config/tradingview/drawings-*.json, served by
// /api/tv-drawings). They are painted at paint time from raw points (unix time, price), so they stay put across
// timeframes the way the trader's own drawings do. Pressing a copied drawing turns it into the trader's own (drawings.ts
// adoptCopy) and takes it off this layer. The toolbar's "hide drawings" switch hides these too. Tools with no case in paintShape are skipped.
import type {
  IChartApi, IPrimitivePaneRenderer, IPrimitivePaneView, ISeriesApi, ISeriesPrimitive, ISeriesPrimitiveAxisView, SeriesAttachedParameter,
  SeriesType, Time,
} from 'lightweight-charts'
import type { Candle, TvShape } from '../api'
import { draw } from './drawings'
import { inkOn, withAlpha } from './drawstyle'
import { barStep, decimalsOf, logicalOfTime, xOfLogical } from './geometry'
import { color, paintShape, resetLabels, type P, type Props } from './paint'

export { openArrow, paintShape, smoothPath, stretchRay, type PtFn, type ShapeLike } from './paint'

export class TvPrimitive implements ISeriesPrimitive<Time> {
  private chart: IChartApi | null = null
  private series: ISeriesApi<SeriesType> | null = null
  private request: (() => void) | null = null
  private shapes: TvShape[] = []
  private tick: number | null = null
  private readonly view: IPrimitivePaneView

  constructor(private candles: () => Candle[]) {
    const self = this
    this.view = { zOrder: () => 'normal', renderer: () => ({ draw: (t) => self.paint(t) } satisfies IPrimitivePaneRenderer) }
  }

  attached(p: SeriesAttachedParameter<Time>) { this.chart = p.chart as IChartApi; this.series = p.series; this.request = p.requestUpdate }
  detached() { this.chart = null; this.series = null; this.request = null }
  private axis: ISeriesPrimitiveAxisView[] = []
  /** TradingView's price tag on the price axis for each horizontal line and ray (its "show price", on by default). */
  updateAllViews() {
    const series = this.series
    this.axis = []
    if (!series || draw.get().hidden) return
    const dec = decimalsOf(this.tick)
    for (const s of this.shapes) {
      const pr = (s.props ?? {}) as Props
      if ((s.tool !== 'LineToolHorzLine' && s.tool !== 'LineToolHorzRay') || pr.visible === false || pr.showPrice === false || !s.points[0]) continue
      const price = s.points[0].price, y = series.priceToCoordinate(price)
      if (y === null) continue
      const back = withAlpha(color(pr, 'linecolor', 'lineColor'), 1)
      this.axis.push({ coordinate: () => y, visible: () => true, text: () => price.toFixed(dec), textColor: () => inkOn(back, '#131313', '#ffffff'), backColor: () => back })
    }
  }
  paneViews() { return [this.view] }
  priceAxisViews() { return this.axis }

  set(shapes: TvShape[], tick: number | null) { this.shapes = shapes; this.tick = tick; this.request?.() }

  private paint(target: Parameters<IPrimitivePaneRenderer['draw']>[0]) {
    const chart = this.chart, series = this.series, c = this.candles()
    if (!chart || !series || !c.length || !this.shapes.length || draw.get().hidden) return
    const step = barStep(c), ts = chart.timeScale(), tick = this.tick, dec = decimalsOf(tick)
    target.useMediaCoordinateSpace(({ context: ctx, mediaSize: { width: W } }) => {
      const pt = (q: { t: number; price: number } | undefined): P | null => {
        if (!q) return null
        const x = xOfLogical(ts, logicalOfTime(c, q.t, step)), y = series.priceToCoordinate(q.price)
        return x === null || y === null ? null : { x, y }
      }
      ctx.save()
      resetLabels()
      for (const s of this.shapes) {
        const pr = s.props ?? {}
        if (pr.visible === false || !s.points.length) continue
        try { paintShape(ctx, s, pt, W, dec, tick, c) } catch { /* one odd drawing must not hide the rest */ }
        ctx.setLineDash([])
      }
      ctx.restore()
    })
  }
}

