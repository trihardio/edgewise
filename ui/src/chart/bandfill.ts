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
