// Claude plan usage ring, ported from Lectern (Lectern/Decisions/Plan usage rings.md): weekly takes two thirds of
// the ring, the five-hour window one third, both filled by percent USED. Unknown is dashed, never shown as 0%.
import { useEffect, useRef, useState } from 'react'
import { api, useQuery, type UsageWindow } from '../api'
import { usePresence } from './ui'

const R = 15.5
const point = (deg: number) => [20 + R * Math.cos((deg * Math.PI) / 180), 20 + R * Math.sin((deg * Math.PI) / 180)]
const WEEKLY_SWEEP = (328 * 2) / 3 // 32° left for the two gaps the round caps need
const ARCS = [
  { name: 'weekly', start: -82, sweep: WEEKLY_SWEEP },
  { name: 'five_hour', start: -82 + WEEKLY_SWEEP + 16, sweep: 328 / 3 },
] as const

function arc(start: number, sweep: number) {
  const [ax, ay] = point(start)
  const [bx, by] = point(start + sweep)
  return `M${ax} ${ay} A${R} ${R} 0 ${sweep > 180 ? 1 : 0} 1 ${bx} ${by}`
}

/** A window whose reset time has passed is not evidence of 0%: wait for a fresh reading. */
const current = (w: UsageWindow | null | undefined) => (w && (!w.resets_at || Date.parse(w.resets_at) > Date.now()) ? w : null)
const pct = (w: UsageWindow | null) => (w ? `${Math.round(w.used_percent)}%` : 'n/a')

function Ring({ weekly, fiveHour, size }: { weekly: UsageWindow | null; fiveHour: UsageWindow | null; size: number }) {
  const windows = { weekly, five_hour: fiveHour }
  return (
    <svg className="usage-ring" viewBox="0 0 40 40" width={size} height={size} fill="none" aria-hidden="true">
      {ARCS.map(({ name, start, sweep }) => {
        const w = windows[name]
        const d = arc(start, sweep)
        return (
          <g key={name} className={`usage-${name}${w ? '' : ' usage-unknown'}`}>
            <path className="usage-track" d={d} pathLength={100} strokeWidth={3} strokeLinecap={w ? 'round' : 'butt'} />
            {(!w || w.used_percent > 0) && (
              <path className="usage-fill" d={d} pathLength={100} strokeWidth={3} strokeLinecap={w ? 'round' : 'butt'}
                strokeDasharray={w ? `${w.used_percent} 100` : '2 8'} />
            )}
          </g>
        )
      })}
    </svg>
  )
}

const when = (iso: string, long: boolean) =>
  new Date(iso).toLocaleString([], long ? { weekday: 'short', hour: 'numeric', minute: '2-digit' } : { hour: 'numeric', minute: '2-digit' })

function Row({ title, w, long }: { title: string; w: UsageWindow | null; long: boolean }) {
  return (
    <div className="uc-row">
      <span>{title}</span>
      <b className="num">{pct(w)}</b>
      <span className="uc-bar" aria-hidden="true"><i style={{ width: `${w ? Math.min(100, Math.max(0, w.used_percent)) : 0}%` }} /></span>
      <small>{w ? `${Math.round(100 - w.used_percent)}% left${w.resets_at ? ` · resets ${when(w.resets_at, long)}` : ''}` : 'No reading yet'}</small>
    </div>
  )
}

/** Bottom-left of every screen (sidebar foot, or the chart's drawing toolbar foot). Polls every 2 minutes and on focus. */
export function UsageMeter() {
  const q = useQuery('usage', api.usage, 120_000)
  const [open, setOpen] = useState(false)
  const presence = usePresence(open)
  const btn = useRef<HTMLButtonElement>(null)
  const [pos, setPos] = useState<{ left?: number; right?: number; top?: number; bottom?: number }>({ left: 0, bottom: 0 })

  const refresh = useRef(q.refresh)
  refresh.current = q.refresh
  useEffect(() => {
    const onFocus = () => { if (!document.hidden) refresh.current() }
    window.addEventListener('focus', onFocus)
    return () => window.removeEventListener('focus', onFocus)
  }, [])

  const c = q.data?.claude
  const weekly = current(c?.weekly)
  const fiveHour = current(c?.five_hour)
  const stale = Boolean(c?.stale) || (Boolean(q.error) && Boolean(c))
  const label = `Claude plan: weekly ${weekly ? `${Math.round(weekly.used_percent)}% used` : 'unavailable'}, five-hour ${fiveHour ? `${Math.round(fiveHour.used_percent)}% used` : 'unavailable'}${stale ? ', last known reading' : ''}`

  const show = () => {
    const r = btn.current?.getBoundingClientRect()
    // under the meter when it sits in the top bar, beside it in the chart's bottom-left corner
    if (r) setPos(r.top < window.innerHeight / 2 ? { right: Math.max(8, window.innerWidth - r.right), top: r.bottom + 8 } : { left: r.right + 8, bottom: Math.max(8, window.innerHeight - r.bottom) })
    setOpen(true)
  }

  return (
    <>
      <button ref={btn} type="button" className={`usage-meter${stale ? ' is-stale' : ''}`} aria-label={label}
        onMouseEnter={show} onMouseLeave={() => setOpen(false)} onFocus={show} onBlur={() => setOpen(false)}
        onKeyDown={(e) => { if (e.key === 'Escape') setOpen(false) }}>
        <Ring weekly={weekly} fiveHour={fiveHour} size={30} />
        <span className="usage-label">Claude</span>
      </button>
      {presence && (
        <div className="usage-card float-in" role="tooltip" data-leaving={presence === 'leaving' || undefined}
          style={{ ...pos, transformOrigin: pos.top !== undefined ? 'top right' : 'bottom left' }}>
          <div className="uc-head">Claude plan usage</div>
          <Row title="This week" w={weekly} long />
          <Row title="Last 5 hours" w={fiveHour} long={false} />
          <small className="uc-foot">
            {q.error && !c ? `Can't read usage: ${q.error.message}`
              : c?.detail ? c.detail
              : c?.checked_at ? `${stale ? 'Last known reading' : 'Checked'} ${when(c.checked_at, false)}. Bots run on this plan.`
              : 'Reading…'}
          </small>
        </div>
      )}
    </>
  )
}
