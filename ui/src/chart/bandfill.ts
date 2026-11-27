// A filled band between two prices on a series' own scale: TradingView's RSI background between 70 and 30.
import type { IPrimitivePaneRenderer, IPrimitivePaneView, ISeriesApi, ISeriesPrimitive, SeriesAttachedParameter, SeriesType, Time } from 'lightweight-charts'

export class BandFill implements ISeriesPrimitive<Time> {
  private series: ISeriesApi<SeriesType> | null = null
  private readonly view: IPrimitivePaneView
  constructor(private readonly hi: number, private readonly lo: number, private readonly color: string) {
    this.view = { zOrder: () => 'bottom', renderer: () => ({ draw: (t) => this.paint(t) } satisfies IPrimitivePaneRenderer) }
  }
  attached(p: SeriesAttachedParameter<Time>) { this.series = p.series }
  detached() { this.series = null }
  updateAllViews() {}
  paneViews() { return [this.view] }
  private paint(target: Parameters<IPrimitivePaneRenderer['draw']>[0]) {
    const s = this.series
    if (!s) return
    const y1 = s.priceToCoordinate(this.hi), y2 = s.priceToCoordinate(this.lo)
    if (y1 === null || y2 === null) return
    target.useMediaCoordinateSpace(({ context: ctx, mediaSize: { width } }) => {
      ctx.fillStyle = this.color
      ctx.fillRect(0, Math.min(y1, y2), width, Math.abs(y2 - y1))
    })
  }
}

/** TradingView's RSI gradient fills: between the RSI line and the 70 band where it is above, green fading from 100 to 70;
 * below 30, red fading from 30 to 0. Reads the series' own points at paint time. */
export class RsiZones implements ISeriesPrimitive<Time> {
  private series: ISeriesApi<SeriesType> | null = null
  private chart: SeriesAttachedParameter<Time>['chart'] | null = null
  private readonly view: IPrimitivePaneView
  constructor(private readonly up: string, private readonly dn: string) {
    this.view = { zOrder: () => 'bottom', renderer: () => ({ draw: (t) => this.paint(t) } satisfies IPrimitivePaneRenderer) }
  }
  attached(p: SeriesAttachedParameter<Time>) { this.series = p.series; this.chart = p.chart }
  detached() { this.series = null; this.chart = null }
  updateAllViews() {}
  paneViews() { return [this.view] }
  private paint(target: Parameters<IPrimitivePaneRenderer['draw']>[0]) {
    const s = this.series, c = this.chart
    if (!s || !c) return
    const ts = c.timeScale(), pts: { x: number; v: number }[] = []
    for (const d of s.data() as { time: Time; value?: number }[]) {
      if (d.value === undefined) continue
      const x = ts.timeToCoordinate(d.time)
      if (x !== null) pts.push({ x, v: d.value })
    }
    if (pts.length < 2) return
    const y = (v: number) => s.priceToCoordinate(v)
    const zone = (ctx: CanvasRenderingContext2D, edge: number, far: number, color: string, above: boolean) => {
      const ye = y(edge), yf = y(far)
      if (ye === null || yf === null) return
      const g = ctx.createLinearGradient(0, yf, 0, ye)
      g.addColorStop(0, color); g.addColorStop(1, color.replace(/[\d.]+\)$/, '0)'))
      ctx.fillStyle = g
      ctx.beginPath(); ctx.moveTo(pts[0].x, ye)
      for (const p of pts) ctx.lineTo(p.x, y(above ? Math.max(p.v, edge) : Math.min(p.v, edge)) ?? ye) // the line, clipped to the zone
      ctx.lineTo(pts[pts.length - 1].x, ye); ctx.closePath(); ctx.fill()
    }
    target.useMediaCoordinateSpace(({ context: ctx }) => { zone(ctx, 70, 100, this.up, true); zone(ctx, 30, 0, this.dn, false) })
  }
}
