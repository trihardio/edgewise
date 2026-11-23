// The bar under the chart: range buttons, the clock in the display timezone, and the price-scale toggles.
import type { Meta } from '../api'
import { tzAbbrev } from '../lib/format'
import { getState, setState } from '../lib/store'
import { useNow } from './clock'
import { pickTf, RANGES, spanOf, type RangeId } from './ranges'
import { candleKey, chartHandle, setUi, toast, useUi } from './state'

function Clock({ tz }: { tz: string }) {
  const now = useNow(1000)
  const t = new Intl.DateTimeFormat('en-GB', { timeZone: tz, hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false }).format(now)
  return <span className="bb-clock num" title={tz}>{t} {tzAbbrev(tz, now)}</span>
}

export function BottomBar({ meta, tf }: { meta: Meta; tf: string }) {
  const scale = useUi((u) => u.scale)

  const go = (id: RangeId) => {
    const span = spanOf(id)
    const { tf: want } = pickTf(span, meta.timeframes)
    if (want !== tf) {
      // the new timeframe's bars load first; the chart applies the range when they arrive
      setUi({ pendingRange: { key: candleKey(getState().symbol, want), span } })
      setState({ tf: want })
    } else {
      const note = chartHandle.current?.showRange(span)
      if (note) toast(note)
    }
  }
  const tip = (id: RangeId) => {
    const { tf: want, bars } = pickTf(spanOf(id), meta.timeframes)
    return id === 'All' ? `All loaded bars, on ${want} bars` : `${id} on ${want} bars${bars ? `, about ${bars} of them` : ''}`
  }

  return (
    <footer className="cv-bottom">
      <div className="bb-ranges" role="group" aria-label="Date range">
        {RANGES.map((r) => (
          <button key={r.id} type="button" className="tb-btn bb-btn" onClick={() => go(r.id)} title={tip(r.id)}>{r.id}</button>
        ))}
      </div>
      <span className="cv-grow" />
      <Clock tz={meta.display_timezone} />
      <span className="tb-sep" />
      <div className="bb-scales" role="group" aria-label="Price scale">
        <button type="button" className="tb-btn bb-btn" aria-pressed={scale.percent} onClick={() => chartHandle.current?.toggle('percent')} title="Percent scale (⌥P)">%</button>
        <button type="button" className="tb-btn bb-btn" aria-pressed={scale.log} onClick={() => chartHandle.current?.toggle('log')} title="Log scale (⌥L)">log</button>
        <button type="button" className="tb-btn bb-btn" aria-pressed={scale.auto} onClick={() => chartHandle.current?.toggle('auto')} title="Auto: fit the price scale to the bars in view">auto</button>
      </div>
    </footer>
  )
}
