// "Candle range" row for the Delta Flow and Volume Profile settings: which candles the profiles count, picked on the chart.
import { fmtDate, tickerOf } from '../lib/format'
import { prefs, rangeKey, setRange } from './prefs'
import { RANGE_TOOL, setTool } from './drawings'
import { toast } from './state'

export function RangeRow({ symbol, tf, tz, onClose }: { symbol: string; tf: string; tz: string; onClose: () => void }) {
  const key = rangeKey(symbol, tf)
  const r = prefs.use((p) => p.ranges[key]) ?? null
  const pick = () => {
    onClose()
    setTool(RANGE_TOOL) // the fixed-range drawing tool (the ✦ in the left toolbar)
    toast('Click the first candle, then the last candle of the range (Esc cancels)')
  }
  return (
    <div className="dfp-range">
      <span className="label">Candle range</span>
      <span className="mute num">
        {r ? `${fmtDate(r.from, tz, tf !== '1d' && tf !== '1w')} to ${fmtDate(r.to, tz, tf !== '1d' && tf !== '1w')}` : 'None: the last bars (above)'}
        {` · ${tickerOf(symbol)} ${tf}`}
      </span>
      <span className="dfp-range-act">
        <button type="button" className="btn btn-quiet btn-sm" onClick={pick}>{r ? 'Pick again' : 'Pick on chart'}</button>
        {r && <button type="button" className="btn btn-quiet btn-sm" onClick={() => setRange(key, null)}>Clear</button>}
      </span>
    </div>
  )
}
