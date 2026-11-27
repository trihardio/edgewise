// Equity curve of a backtest, with the in-sample / out-of-sample cut drawn and labelled.
// The chart is created once; new results only replace its data.
import { createChart, LineSeries, LineStyle, type IChartApi, type IPriceLine, type ISeriesApi, type Time, type UTCTimestamp } from 'lightweight-charts'
import { useEffect, useRef, useState } from 'react'
import { fmtDate } from '../lib/format'

const css = (name: string) => getComputedStyle(document.documentElement).getPropertyValue(name).trim()

/** Axis money: 93,882,110 reads as 93.9M; small accounts keep grouped whole units. */
function fmtAxisMoney(v: number): string {
  const a = Math.abs(v)
  if (a >= 1e9) return (v / 1e9).toFixed(2) + 'B'
  if (a >= 1e6) return (v / 1e6).toFixed(1) + 'M'
  return v.toLocaleString('en-US', { maximumFractionDigits: 0 })
}

/** `label` names the line when there is no cut (default In-sample), e.g. a stocks batch's pooled out-of-sample path. */
export function EquityChart({ equity, cut, tz, label = 'In-sample' }: { equity: { t: number; v: number }[]; cut: number | null; tz: string; label?: string }) {
  const box = useRef<HTMLDivElement>(null)
  const chart = useRef<IChartApi | null>(null)
  const isS = useRef<ISeriesApi<'Line'> | null>(null)
  const oosS = useRef<ISeriesApi<'Line'> | null>(null)
  const cutT = useRef<number | null>(null)
  const startLine = useRef<IPriceLine | null>(null)
  const placeRef = useRef(() => {})
  const [cutX, setCutX] = useState<{ x: number; flip: boolean } | null>(null)

  useEffect(() => {
    const c = createChart(box.current!, {
      autoSize: true,
      layout: { background: { color: 'transparent' }, textColor: css('--text-2'), fontFamily: css('--font-num'), fontSize: 11, attributionLogo: false },
      grid: { vertLines: { visible: false }, horzLines: { color: css('--line') } },
      rightPriceScale: { borderColor: css('--line') },
      timeScale: { borderColor: css('--line'), minBarSpacing: 0.01, allowBoldLabels: false, tickMarkFormatter: (t: Time) => fmtDate(t as number, tz).slice(3) },
      localization: { timeFormatter: (t: Time) => fmtDate(t as number, tz) },
      crosshair: { vertLine: { color: css('--faint'), labelBackgroundColor: css('--active') }, horzLine: { color: css('--faint'), labelBackgroundColor: css('--active') } },
      handleScale: false,
      handleScroll: false,
    })
    const fmt = { type: 'custom' as const, minMove: 1, formatter: fmtAxisMoney }
    isS.current = c.addSeries(LineSeries, { color: css('--mute'), lineWidth: 2, lineStyle: LineStyle.Solid, priceFormat: fmt, lastValueVisible: false, priceLineVisible: false })
    oosS.current = c.addSeries(LineSeries, { color: css('--text-1'), lineWidth: 2, priceFormat: fmt, priceLineVisible: false })
    // the label sits right of the cut, or left of it when the cut is near the right edge
    const place = () => {
      const x = cutT.current === null ? null : c.timeScale().timeToCoordinate(cutT.current as UTCTimestamp)
      setCutX(x === null ? null : { x, flip: x > (box.current?.clientWidth ?? 0) - 230 })
    }
    placeRef.current = place
    c.timeScale().subscribeVisibleLogicalRangeChange(place)
    chart.current = c
    const ro = new ResizeObserver(() => requestAnimationFrame(() => { if (chart.current !== c) return; c.timeScale().fitContent(); place() }))
    ro.observe(box.current!)
    return () => { ro.disconnect(); c.remove(); chart.current = null; startLine.current = null }
  }, [tz])

  useEffect(() => {
    const c = chart.current
    if (!c || !isS.current || !oosS.current) return
    const pts = equity.map((p) => ({ time: p.t as UTCTimestamp, value: p.v }))
    // the first point at or after the cut starts the out-of-sample line; both lines share it
    const i = cut === null ? -1 : pts.findIndex((p) => p.time >= cut)
    isS.current.setData(i < 0 ? pts : pts.slice(0, i + 1))
    oosS.current.setData(i < 0 ? [] : pts.slice(i))
    cutT.current = i < 0 ? null : pts[i].time
    // the starting balance, so the eye sees at once whether the curve ends above or below it
    if (startLine.current) isS.current.removePriceLine(startLine.current)
    startLine.current = pts.length ? isS.current.createPriceLine({ price: pts[0].value, color: css('--line-hover'), lineWidth: 1, lineStyle: LineStyle.Dashed, axisLabelVisible: false }) : null
    c.timeScale().fitContent()
    requestAnimationFrame(() => placeRef.current())
  }, [equity, cut])

  return (
    <div className="eq">
      <div className="eq-key" aria-hidden="true">
        <span><i style={{ background: 'var(--mute)' }} />{cut === null ? label : 'In-sample'}</span>
        {cut !== null && <span><i style={{ background: 'var(--text-1)' }} />Out-of-sample</span>}
      </div>
      <div ref={box} className="eq-canvas" role="img" aria-label={cut ? `Equity curve. Out-of-sample from ${fmtDate(cut, tz)}.` : 'Equity curve.'} />
      {cut !== null && cutX !== null && (
        <div className="eq-cut" data-flip={cutX.flip} style={{ transform: `translateX(${cutX.x}px)` }} aria-hidden="true">
          <span>Out-of-sample from {fmtDate(cut, tz)}</span>
        </div>
      )}
    </div>
  )
}
