// TradingView's last-price tag on the price axis: the price and, under it, the time left until the bar closes, ticking
// every second. Green when the last bar is up, red when down. Replaces the series' own one-line last-value label.
import type { IPrimitivePaneRenderer, IPrimitivePaneView, ISeriesApi, ISeriesPrimitive, SeriesAttachedParameter, SeriesType, Time } from 'lightweight-charts'

export interface LastInfo { price: number; text: string; up: boolean; closeAt: number | null }

/** "11:29:53", "29:53" or "0:05": the time left until `closeAt` (unix s), or '' when the bar is not running now. */
export function countdown(closeAt: number | null, now = Date.now() / 1000, span = Infinity): string {
  if (closeAt === null) return ''
  const left = Math.ceil(closeAt - now)
  if (left <= 0 || left > span) return ''
  const h = Math.floor(left / 3600), m = Math.floor((left % 3600) / 60), s = left % 60
  const pad = (n: number) => String(n).padStart(2, '0')
  return h ? `${h}:${pad(m)}:${pad(s)}` : `${m}:${pad(s)}`
}

export class LastTag implements ISeriesPrimitive<Time> {
  private series: ISeriesApi<SeriesType> | null = null
  private timer = 0
  rect: { top: number; bottom: number } | null = null // where it was drawn, so other tags keep clear of it
  private readonly view: IPrimitivePaneView
  constructor(private readonly info: () => (LastInfo & { span: number }) | null, private readonly colors: { up: string; down: string; text: string; font: string }) {
    this.view = { zOrder: () => 'top', renderer: () => ({ draw: (t) => this.paint(t) } satisfies IPrimitivePaneRenderer) }
  }
  attached(p: SeriesAttachedParameter<Time>) {
    this.series = p.series
    // tick every second; a removed chart (it does not detach its primitives) stops the timer on its first refusal
    this.timer = window.setInterval(() => { try { if (this.series) p.requestUpdate() } catch { this.detached() } }, 1000)
  }
  detached() { this.series = null; window.clearInterval(this.timer) }
  updateAllViews() {}
  priceAxisPaneViews() { return [this.view] }
  private paint(target: Parameters<IPrimitivePaneRenderer['draw']>[0]) {
    const s = this.series, i = this.info()
    this.rect = null
    if (!s || !i) return
    const y = s.priceToCoordinate(i.price)
    if (y === null) return
    const left = countdown(i.closeAt, Date.now() / 1000, i.span)
    target.useMediaCoordinateSpace(({ context: ctx, mediaSize: { width, height } }) => {
      const h = left ? 34 : 20, top = Math.max(0, Math.min(height - h, y - 10))
      this.rect = { top, bottom: top + h }
      ctx.fillStyle = i.up ? this.colors.up : this.colors.down
      ctx.fillRect(0, top, width, h)
      ctx.fillStyle = this.colors.text; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'
      ctx.font = `12px ${this.colors.font}`
      ctx.fillText(i.text, 6, top + 10)
      if (left) { ctx.globalAlpha = 0.85; ctx.fillText(left, 6, top + 25); ctx.globalAlpha = 1 }
    })
  }
}
