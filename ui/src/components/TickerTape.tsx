// Scrolling strip of the biggest Binance USDT spot movers over the last hour. Not mounted here: the shell mounts it.
import { useLayoutEffect, useRef, useState, type CSSProperties } from 'react'
import { api, useQuery, type Mover } from '../api'
import { setState } from '../lib/store'
import './ticker.css'

const SPEED_PX_PER_S = 40

const price = (n: number) => n.toLocaleString('en-US', { maximumFractionDigits: n >= 1 ? 2 : 6 })

function Item({ m }: { m: Mover }) {
  const up = m.change_pct >= 0
  return (
    <button type="button" className="tape-item" onClick={() => setState({ symbol: m.symbol, view: 'chart' })}>
      <span className="tape-sym">{m.ticker}</span>
      <span className={`num ${up ? 'up' : 'dn'}`}>
        {up ? '+' : '−'}{Math.abs(m.change_pct).toFixed(2)}%
      </span>
      <span className="num tape-px">{price(m.last)}</span>
    </button>
  )
}

export function TickerTape() {
  const movers = useQuery('movers', () => api.movers(20), 60_000)
  const list = movers.data?.movers ?? []
  const halfRef = useRef<HTMLDivElement>(null)
  const [duration, setDuration] = useState(0)

  // One copy's width sets the loop length, so translateX(-50%) lands exactly on the second copy.
  useLayoutEffect(() => {
    const el = halfRef.current
    if (!el) return
    const measure = () => setDuration(el.getBoundingClientRect().width / SPEED_PX_PER_S)
    measure()
    const ro = new ResizeObserver(measure)
    ro.observe(el)
    return () => ro.disconnect()
  }, [list.length])

  if (!list.length) {
    return (
      <div className="tape" role="status">
        <span className="tape-msg">{movers.error ? 'Movers unavailable' : 'Loading movers'}</span>
      </div>
    )
  }

  const style = { '--tape-dur': `${duration || 60}s` } as CSSProperties
  return (
    <div className="tape" aria-label="Biggest 1h movers, Binance USDT spot">
      <div className="tape-track" style={style}>
        <div className="tape-half" ref={halfRef}>
          {list.map((m) => <Item key={m.symbol} m={m} />)}
        </div>
        <div className="tape-half tape-dup" aria-hidden="true">
          {list.map((m) => <Item key={m.symbol} m={m} />)}
        </div>
      </div>
    </div>
  )
}
