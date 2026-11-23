// News: three panels, US stocks, IDX stocks and crypto, each from its own free feeds (config/news.yaml via
// GET /api/news/{group}). Headlines are parsed, never read by a model, so this screen costs no Claude tokens.
// Each panel refreshes every minute; headlines that arrived since the last refresh carry a dot.
import { ExternalLink } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { api, useQuery, type Meta, type NewsFeed, type NewsGroup, type NewsItem } from '../api'
import { Notice, Skeleton } from '../components/ui'
import { fmtDate, tickerOf } from '../lib/format'
import { setState } from '../lib/store'
import './news.css'

const GROUPS: { id: NewsGroup; label: string }[] = [
  { id: 'us', label: 'US stocks' }, { id: 'idx', label: 'IDX stocks' }, { id: 'crypto', label: 'Crypto' },
]
type Filter = 'all' | 'watchlist'

function useNow(everyMs: number) {
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => { const id = setInterval(() => setNow(Date.now()), everyMs); return () => clearInterval(id) }, [everyMs])
  return now
}

const ago = (t: number, now: number) => {
  const m = Math.max(0, Math.round((now / 1000 - t) / 60))
  return m < 1 ? 'now' : m < 60 ? `${m}m` : m < 48 * 60 ? `${Math.floor(m / 60)}h` : `${Math.floor(m / 1440)}d`
}

function Headline({ it, tz, now, fresh }: { it: NewsItem; tz: string; now: number; fresh: boolean }) {
  return (
    <li className="nw-item" data-fresh={fresh || undefined}>
      <p className="nw-meta">
        {it.published ? <time className="num" dateTime={new Date(it.published * 1000).toISOString()} title={fmtDate(it.published, tz, true)}>{ago(it.published, now)}</time>
          : <span>—</span>}
        <span>{it.source}</span>
        {fresh && <span className="sr-only">new</span>}
      </p>
      <a className="nw-title" href={it.url} target="_blank" rel="noreferrer noopener">
        {it.title}<ExternalLink size={12} strokeWidth={1.8} aria-hidden="true" />
      </a>
      {it.summary && <p className="nw-sum">{it.summary}</p>}
      {it.tags.length > 0 && (
        <p className="nw-tags">
          {it.tags.map((s) => (
            <button key={s} type="button" className="nw-tag num" title={`Open ${s} on the chart`} onClick={() => setState({ symbol: s, view: 'chart' })}>
              {tickerOf(s)}
            </button>
          ))}
        </p>
      )}
    </li>
  )
}

function Panel({ group, label, filter, tz, now }: { group: NewsGroup; label: string; filter: Filter; tz: string; now: number }) {
  const q = useQuery<NewsFeed>(`news:${group}`, () => api.news(group), 60_000)
  const data = q.data
  // ids seen before this refresh: anything else that lands is "new" until the next one
  const seen = useRef<Set<string> | null>(null)
  const [fresh, setFresh] = useState<Set<string>>(new Set())
  useEffect(() => {
    if (!data) return
    const ids = data.items.map((i) => i.id)
    if (seen.current) setFresh(new Set(ids.filter((id) => !seen.current!.has(id))))
    seen.current = new Set([...(seen.current ?? []), ...ids])
  }, [data])

  const items = (data?.items ?? []).filter((i) => filter === 'all' || i.tags.length > 0)
  const down = data?.sources.filter((s) => s.error) ?? []
  return (
    <section className="nw-panel" aria-labelledby={`nw-${group}`}>
      <header className="nw-head">
        <h2 id={`nw-${group}`}>{label}</h2>
        <span className="mute num">{data ? `${items.length} · updated ${ago(data.fetched_at, now)}` : ''}</span>
      </header>
      {data && (
        <p className="nw-sources mute" title={down.map((s) => `${s.name}: ${s.error}`).join('\n') || undefined}>
          {data.sources.map((s) => s.name).join(' · ')}
          {down.length > 0 && <span className="nw-down"> · {down.length} not answering</span>}
        </p>
      )}
      <div className="nw-scroll" aria-live="polite">
        {!data && q.error && (
          <Notice title={`${label} news didn't load`} action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>
            {q.error.message}
          </Notice>
        )}
        {!data && !q.error && <div className="nw-skel">{[0, 1, 2, 3, 4].map((i) => <Skeleton key={i} h={54} />)}</div>}
        {data && items.length === 0 && (
          <p className="nw-empty mute">{filter === 'watchlist' ? 'No headline names a watchlist symbol right now.' : 'No headlines from these feeds right now.'}</p>
        )}
        {items.length > 0 && (
          <ol className="nw-list">
            {items.map((it) => <Headline key={it.id} it={it} tz={tz} now={now} fresh={fresh.has(it.id)} />)}
          </ol>
        )}
      </div>
    </section>
  )
}

export default function NewsView({ meta }: { meta: Meta }) {
  const [filter, setFilter] = useState<Filter>('all')
  const now = useNow(30_000)
  return (
    <div className="nw">
      <div className="nw-bar" role="toolbar" aria-label="News controls">
        <div className="nw-grp" role="group" aria-label="Show">
          <button type="button" className="tb-btn" aria-pressed={filter === 'all'} onClick={() => setFilter('all')}>All</button>
          <button type="button" className="tb-btn" aria-pressed={filter === 'watchlist'} onClick={() => setFilter('watchlist')}
            title="Only headlines that name a symbol in config/markets.yaml watchlists">Watchlist</button>
        </div>
        <span className="nw-note mute">Free feeds, refreshed every minute. No AI reads them, so no Claude tokens.</span>
      </div>
      <div className="nw-cols">
        {GROUPS.map((g) => <Panel key={g.id} group={g.id} label={g.label} filter={filter} tz={meta.display_timezone} now={now} />)}
      </div>
    </div>
  )
}
