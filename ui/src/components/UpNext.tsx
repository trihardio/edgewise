// "Coming up" in the top bar: the next market-moving events with a countdown, rolling up one at a time. An event with an
// official stream shows a red LIVE badge while its window is open; clicking it opens that stream in the browser.
// LIVE is the clock, not a check of the stream (see src/edgewise/events.py); the official page says if it is broadcasting.
import { useEffect, useState } from 'react'
import { api, useQuery, type UpcomingEvent } from '../api'
import './upnext.css'

const ROLL_MS = 4500
const SHOWN = 4 // rolled through when nothing is live

function fmtIn(sec: number) {
  if (sec <= 0) return 'now'
  if (sec < 60) return 'in under a minute'
  const m = Math.floor(sec / 60)
  if (m < 60) return `in ${m} min`
  const h = Math.floor(m / 60)
  if (h < 24) return `in ${h} h ${String(m % 60).padStart(2, '0')} min`
  const d = Math.floor(h / 24)
  return `in ${d} day${d === 1 ? '' : 's'}`
}

const KIND: Record<UpcomingEvent['kind'], string> = { fed: 'Fed', president: 'President', data: 'Data' }

export function UpNext({ tz }: { tz: string }) {
  const q = useQuery('events', api.events, 60_000)
  const [now, setNow] = useState(() => Date.now() / 1000)
  const [i, setI] = useState(0)
  const [paused, setPaused] = useState(false)
  useEffect(() => {
    const id = setInterval(() => setNow(Date.now() / 1000), 1000)
    return () => clearInterval(id)
  }, [])

  // live is re-read from this clock, so a badge appears and goes without waiting for the next fetch
  const all = (q.data?.events ?? [])
    .map((e) => ({ ...e, live: !!e.url && e.start <= now && now < e.end }))
    .filter((e) => e.end > now || (!e.url && e.start + 300 > now))
  const live = all.filter((e) => e.live)
  const shown = live.length ? live : all.slice(0, SHOWN)

  useEffect(() => {
    if (paused || shown.length < 2) return
    const id = setInterval(() => setI((n) => n + 1), ROLL_MS)
    return () => clearInterval(id)
  }, [paused, shown.length])

  if (!shown.length) return null
  const e = shown[i % shown.length]
  const when = new Intl.DateTimeFormat([], { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', timeZone: tz, timeZoneName: 'short' }).format(e.start * 1000)
  const body = (
    <>
      {e.live && <span className="up-live"><i aria-hidden="true" />LIVE</span>}
      <span className="up-kind">{KIND[e.kind]}</span>
      <span className="up-title">{e.title}</span>
      {!e.live && <span className="up-in num">{fmtIn(e.start - now)}</span>}
    </>
  )
  return (
    <div className="up-bar" role="group" aria-label="Coming up" onMouseEnter={() => setPaused(true)} onMouseLeave={() => setPaused(false)}
      onFocus={() => setPaused(true)} onBlur={() => setPaused(false)}>
      {e.url
        ? <button key={`${e.start}:${e.title}`} type="button" className="up-item" title={`${when}. Opens the official stream.`}
            onClick={() => window.open(e.url!, '_blank', 'noopener,noreferrer')}>{body}</button>
        : <span key={`${e.start}:${e.title}`} className="up-item" title={when}>{body}</span>}
      {shown.length > 1 && (
        <span className="up-dots" role="img" aria-label={`Event ${(i % shown.length) + 1} of ${shown.length}`}>
          {shown.map((_, k) => <i key={k} data-on={k === i % shown.length} />)}
        </span>
      )}
    </div>
  )
}
