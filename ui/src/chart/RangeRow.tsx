// "Candle ranges" for the Delta Flow and Volume Profile settings: the candles they count, picked on the chart. Each range
// has its own profile. On the chart, click a range to select it; drag it or its sides; Delete removes it (input.ts).
import { fmtDate, tickerOf } from '../lib/format'
import { NO_RANGES, prefs, rangeKey, setRanges } from './prefs'
import { RANGE_TOOL, setTool } from './drawings'
import { toast } from './state'

export function RangeRow({ symbol, tf, tz, onClose }: { symbol: string; tf: string; tz: string; onClose: () => void }) {
  const key = rangeKey(symbol, tf), timed = tf !== '1d' && tf !== '1w'
  const ranges = prefs.use((p) => p.ranges[key]) ?? NO_RANGES
  const pick = () => {
    onClose()
    setTool(RANGE_TOOL) // the fixed-range drawing tool (the ✦ in the left toolbar)
    toast('Click the first candle, then the last candle of the range (Esc cancels)')
  }
  return (
    <div className="dfp-range">
      <span className="label">Candle ranges</span>
      <span className="mute">{ranges.length ? 'Click one on the chart to move, resize or delete it' : 'None: the last bars (above)'}{` · ${tickerOf(symbol)} ${tf}`}</span>
      {ranges.map((r) => {
        const name = `${fmtDate(r.from, tz, timed)} to ${fmtDate(r.to, tz, timed)}`
        return (
          <span key={r.id} className="dfp-range-item">
            <span className="num">{name}</span>
            <button type="button" className="btn btn-quiet btn-sm" aria-label={`Remove ${name}`} onClick={() => setRanges(key, ranges.filter((x) => x.id !== r.id))}>Remove</button>
          </span>
        )
      })}
      <span className="dfp-range-act">
        <button type="button" className="btn btn-quiet btn-sm" onClick={pick}>{ranges.length ? 'Add another on chart' : 'Pick on chart'}</button>
        {ranges.length > 0 && <button type="button" className="btn btn-quiet btn-sm" onClick={() => setRanges(key, [])}>Clear all</button>}
      </span>
    </div>
  )
}
