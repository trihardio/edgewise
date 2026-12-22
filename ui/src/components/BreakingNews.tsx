// The bell in the top bar: breaking news across all markets (GET /api/news/breaking). Only stories that passed the server's
// verification rules (config/news.yaml, `breaking:`) arrive here; each row opens its article in a new tab. The badge counts
// stories newer than the last time the list was opened. Native popover: light dismiss and Esc come free.
import { Megaphone } from 'lucide-react'
import { useEffect, useRef, useState, type CSSProperties } from 'react'
import { api, useQuery, type BreakingItem, type NewsGroup } from '../api'
import { ago } from '../lib/format'
import './breaking.css'

const SEEN = 'edgewise.breaking.seen'
const MARKET: Record<NewsGroup, string> = { us: 'US', idx: 'IDX', crypto: 'Crypto', macro: 'FX & commodities' }
const basisText = (i: BreakingItem) =>
  i.basis === 'official' ? `Official announcement · ${i.outlets.join(', ')}`
    : i.basis === 'trusted' ? `Trusted outlet · ${i.outlets.join(', ')}`
      : `Confirmed by ${i.outlets.length} outlets · ${i.outlets.join(', ')}`

export function BreakingNews() {
  const q = useQuery('breaking', api.breaking, 60_000)
  const [seen, setSeen] = useState(() => Number(localStorage.getItem(SEEN)) || 0)
  const pop = useRef<HTMLDivElement>(null)
  const bell = useRef<HTMLButtonElement>(null)
  const [style, setStyle] = useState<CSSProperties>({})
  // hangs under its own bell (not the window's corner) and grows out of the point below it
  const place = () => {
    const r = bell.current?.getBoundingClientRect()
    if (!r) return
    const w = Math.min(460, window.innerWidth - 24)
    const left = Math.max(8, Math.min(r.right - w, window.innerWidth - w - 8))
    setStyle({ top: r.bottom + 6, left, right: 'auto', transformOrigin: `${r.left + r.width / 2 - left}px top` })
  }
  const items = q.data?.items ?? []
  const newest = Math.max(0, ...items.map((i) => i.published))
  const fresh = items.filter((i) => i.published > seen).length

  // opening the list marks everything in it as seen
  useEffect(() => {
    const el = pop.current
    if (!el) return
    const onToggle = (e: Event) => {
      if ((e as ToggleEvent).newState !== 'open' || !newest) return
      localStorage.setItem(SEEN, String(newest))
      setSeen(newest)
    }
    el.addEventListener('toggle', onToggle)
    return () => el.removeEventListener('toggle', onToggle)
  }, [newest])

  const now = Date.now()
  return (
    <>
      <button ref={bell} type="button" className="bk-btn" popoverTarget="breaking-news" onClick={place} aria-label={`Breaking news${fresh ? `, ${fresh} new` : ''}`}
        title="Breaking news that can move your markets">
        <Megaphone size={17} strokeWidth={1.6} aria-hidden="true" />
        {fresh > 0 && <b className="bk-badge num" aria-hidden="true">{fresh > 9 ? '9+' : fresh}</b>}
      </button>
      <div id="breaking-news" ref={pop} popover="auto" className="bk-pop" role="dialog" aria-label="Breaking news" style={style}>
        <header className="bk-head">
          <h2>Breaking news</h2>
          <span className="mute num">{q.data ? `last ${q.data.hours} h · all markets` : ''}</span>
        </header>
        {q.error && !q.data
          ? <p className="bk-empty">Could not check the news sources: {q.error.message}</p>
          : !q.data
            ? <p className="bk-empty mute">Checking the sources…</p>
            : items.length === 0
              ? <p className="bk-empty">Nothing verified and high-impact in the last {q.data.hours} h.</p>
              : (
                <ul className="bk-list">
                  {items.map((i) => (
                    <li key={i.id}>
                      <a href={i.url} target="_blank" rel="noopener noreferrer" data-fresh={i.published > seen || undefined}>
                        <span className="bk-meta">
                          <time className="num" dateTime={new Date(i.published * 1000).toISOString()}>{ago(i.published, now)}</time>
                          {i.labels.slice(0, 2).map((l) => <span key={l} className="bk-chip">{l}</span>)}
                          <span>{i.markets.map((m) => MARKET[m]).join(' · ')}</span>
                        </span>
                        <span className="bk-title">{i.title}</span>
                        <span className="bk-basis mute">{basisText(i)}</span>
                      </a>
                    </li>
                  ))}
                </ul>
              )}
        <p className="bk-foot mute">Shown only when an official source posts it, a trusted newsroom runs it, or 2+ outlets match. Rumours and denied stories are dropped. Sourced is not proven: read the article before you trade.</p>
      </div>
    </>
  )
}
